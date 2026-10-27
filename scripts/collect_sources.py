# -*- coding: utf-8 -*-
"""资料检索与快照：按关键词在注册表里的各资料源检索，把命中的文档登记到
research_manifest.json 的 documents，并把正文快照存到 run 目录。

用法：
  python collect_sources.py --run-dir runs/xxx --keywords 关键词1 关键词2 [--registry config/source_registry.yaml]
         [--sources internal-kb,feishu-wiki,official-wiki] [--max-hits 20] [--urls URL ...] [--max-fetch 30]
  python collect_sources.py --run-dir runs/xxx --keywords ... --lark-plan     # 只打印飞书 raw 方式要执行的命令

三种资料源的差异：
  local_directory  遍历目录，按文件名 / 标题 / 正文子串打分，读 md txt docx（pdf 需 pypdf）。
  lark_wiki        用本机已登录的 lark-cli：+node-get 解析根节点，+node-list 限深遍历，
                   docs +fetch 拉 docx 正文（markdown）。不存任何凭证。
                   Microsoft Store 版 Python 的子进程读不到 lark-cli 令牌，此时用 raw 方式：
                   Claude 在 shell 里执行 lark-cli 并把 JSON 存到 <run>/sources/lark_raw/，脚本再读取。
  xtool_kb_api     xTool 内部知识检索接口（references/xtool_kb_api.md）。传 --query 的问题，
                   返回带出处的知识片段，按 knowledge_id 合并成文档，片段原文即摘录。
                   令牌只从环境变量 XTOOL_KB_TOKEN 或 config/secrets.env 读取。
  web_allowlist    只抓 seed_urls 与 --urls 中域名在 allowed_domains 内的页面，不向外爬。
  web_search       不由脚本处理。Claude 用 WebSearch 找到的外部参考，只能手工登记为 inspiration_only。

脚本只负责「找到并登记文档」，claims 由 Claude 阅读快照后填写。
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

from _common import (
    SKILL_ROOT,
    dump_json,
    load_json,
    load_profiles,
    load_registry,
    now_iso,
    run_paths,
    read_text,
    write_text,
    info,
    die,
)

TEXT_EXT = {".md", ".txt", ".markdown"}


# ---- 关键词 -----------------------------------------------------------------
def expand_keywords(keywords: list[str]) -> list[str]:
    """把别名表里的同义词补进来，提升召回。"""
    out = list(dict.fromkeys(k.strip() for k in keywords if k.strip()))
    try:
        glossary = load_profiles().get("glossary", []) or []
    except SystemExit:
        glossary = []
    lowered = {k.lower() for k in out}
    for entry in glossary:
        names = [entry.get("canonical", "")] + list(entry.get("aliases", []) or [])
        names = [n for n in names if n]
        if any(n.lower() in lowered for n in names):
            for n in names:
                if n.lower() not in lowered:
                    out.append(n)
                    lowered.add(n.lower())
    return out


def score_text(keywords: list[str], name: str, title: str, body: str) -> int:
    score = 0
    nl, tl, bl = name.lower(), title.lower(), body.lower()
    for k in keywords:
        kl = k.lower()
        if kl in nl:
            score += 5
        if kl in tl:
            score += 3
        score += min(bl.count(kl), 20)
    return score


def excerpts(keywords: list[str], body: str, limit: int = 5) -> list[str]:
    out: list[str] = []
    for line in body.splitlines():
        s = line.strip()
        if not s:
            continue
        if any(k.lower() in s.lower() for k in keywords):
            out.append(s[:200])
            if len(out) >= limit:
                break
    return out


def sha12(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()[:12]


def first_heading(body: str, fallback: str) -> str:
    m = re.search(r"^\s*title:\s*(.+)$", body, re.M)
    if m:
        return m.group(1).strip().strip('"').strip("'")
    m = re.search(r"^#\s+(.+)$", body, re.M)
    return m.group(1).strip() if m else fallback


def frontmatter_version(body: str) -> str:
    """优先取文档自己声明的版本 / 更新日期（frontmatter 的 updated / version / date），没有返回空。"""
    head = body[:2000]
    for key in ("version", "updated", "date", "last_updated"):
        m = re.search(rf"^\s*{key}:\s*(.+)$", head, re.M | re.I)
        if m:
            return m.group(1).strip().strip('"').strip("'")
    return ""


def _match_any(rel: str, name: str, patterns: list[str]) -> bool:
    from fnmatch import fnmatch

    rel_posix = rel.replace("\\", "/")
    for pat in patterns:
        if fnmatch(name, pat) or fnmatch(rel_posix, pat) or rel_posix.startswith(pat.rstrip("*/") + "/"):
            return True
    return False


# ---- 本地目录 ---------------------------------------------------------------
def extract_docx(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        return f"[docx 解析失败: {e}]"
    xml = re.sub(r"</w:p>", "\n", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    return html.unescape(text)


def extract_pdf(path: Path) -> str | None:
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError:
        return None
    try:
        reader = PdfReader(str(path))
        return "\n".join((pg.extract_text() or "") for pg in reader.pages)
    except Exception as e:  # noqa: BLE001
        return f"[pdf 解析失败: {e}]"


def collect_local(src: dict, keywords: list[str], max_hits: int) -> tuple[list[dict], list[str]]:
    root = Path(src["path"])
    if not root.is_absolute():
        root = SKILL_ROOT / root
    notes: list[str] = []
    if not root.exists():
        notes.append(f"目录不存在：{root}")
        return [], notes
    include = src.get("include") or ["*.md", "*.txt", "*.docx", "*.pdf"]
    exclude_dirs = set(src.get("exclude_dirs") or [])
    exclude_files = list(src.get("exclude_files") or [])
    always_include = list(src.get("always_include") or [])
    hits: list[dict] = []
    for pattern in include:
        for f in root.rglob(pattern):
            if any(part in exclude_dirs for part in f.parts):
                continue
            if not f.is_file():
                continue
            rel = str(f.relative_to(root)).replace("\\", "/")
            if exclude_files and _match_any(rel, f.name, exclude_files):
                continue
            forced = bool(always_include) and _match_any(rel, f.name, always_include)
            ext = f.suffix.lower()
            if ext in TEXT_EXT:
                body = read_text(f)
            elif ext == ".docx":
                body = extract_docx(f)
            elif ext == ".pdf":
                body = extract_pdf(f)
                if body is None:
                    notes.append(f"跳过 PDF（未安装 pypdf）：{f.relative_to(root)}")
                    continue
            else:
                continue
            title = first_heading(body, f.stem)
            sc = score_text(keywords, f.name, title, body)
            if sc <= 0 and not forced:
                continue
            mtime = datetime.fromtimestamp(f.stat().st_mtime).astimezone().isoformat(timespec="seconds")
            declared = frontmatter_version(body)
            hit = {
                "source_id": src["id"],
                "authority": src["authority"],
                "ref": rel,
                "abs_path": str(f),
                "title": title,
                # 文档自己声明的版本 / 日期优先；没有才退回文件修改时间（复制、拉取都会刷新 mtime，不可靠）
                "version_or_date": declared or f"文件修改时间 {mtime}",
                "score": sc,
                "excerpts": excerpts(keywords, body),
                "_body": body,
            }
            if forced and sc <= 0:
                hit["note"] = "always_include 命中，未含关键词，按制作 / SOP 类文档始终登记"
            hits.append(hit)
    hits.sort(key=lambda h: -h["score"])
    forced_hits = [h for h in hits if h.get("note", "").startswith("always_include")]
    ranked = [h for h in hits if h not in forced_hits][:max_hits]
    return ranked + forced_hits, notes


# ---- 飞书 Wiki --------------------------------------------------------------
# 两种工作方式：
#   live  脚本直接调 lark-cli（普通 Python 可用）。
#   raw   Claude 先在 shell 里跑 lark-cli，把 JSON 输出存到 <run>/sources/lark_raw/，脚本再读取。
#         Microsoft Store 版 Python 运行在沙箱里，子进程读不到 Windows 凭据管理器中的 lark-cli 令牌，
#         此时只能用 raw 方式。lark_plan() 会把要跑的命令打印出来。

def _store_python() -> bool:
    return "WindowsApps" in sys.executable


def _parse_lark_output(raw: str) -> dict | None:
    """lark-cli 会在 JSON 前打印一行 'Found N node(s)' 之类的文字，要跳过。"""
    start = raw.find("{")
    if start < 0:
        return None
    try:
        return json.loads(raw[start:])
    except json.JSONDecodeError:
        return None


def lark_json(args: list[str]) -> dict:
    exe = shutil.which("lark-cli")
    if not exe:
        return {"ok": False, "error": {"message": "未找到 lark-cli，请先安装并登录"}}
    try:
        proc = subprocess.run([exe, *args, "--format", "json"], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": {"message": "lark-cli 超时"}}
    raw = (proc.stdout or "") + (proc.stderr or "")
    d = _parse_lark_output(raw)
    if d is None:
        return {"ok": False, "error": {"message": raw.strip()[:300] or "无输出"}}
    return d


def node_token_from(ref: str) -> str:
    m = re.search(r"/(?:wiki|docx|docs)/([A-Za-z0-9]+)", ref)
    return m.group(1) if m else ref.strip()


def wiki_host(ref: str) -> str:
    u = urlparse(ref)
    return u.netloc if u.netloc else "feishu.cn"


def lark_plan(src: dict, raw_dir: Path) -> None:
    """打印 raw 方式需要在 shell 里执行的命令。"""
    identity = src.get("identity", "user")
    roots = src.get("root_nodes") or []
    rd = raw_dir.as_posix()
    info("")
    info("飞书 raw 方式：在 shell（不是 Python）里执行下面的命令，把输出存到 lark_raw/，然后重新运行本脚本。")
    info(f'mkdir -p "{rd}"')
    for r in roots:
        ref = r.get("url") or r.get("node_token") or ""
        tok = node_token_from(ref)
        info(f"# 根节点：{r.get('label', ref)}")
        info(f'lark-cli wiki +node-get --node-token {tok} --as {identity} --format json > "{rd}/node_{tok}.json"')
        info(f'lark-cli wiki +node-list --space-id <space_id> --parent-node-token {tok} --page-all --as {identity} --format json > "{rd}/list_{tok}.json"')
    info("# 对需要正文的 docx 节点（从 list_*.json 里挑，标题相关的优先）：")
    info(f'lark-cli docs +fetch --doc https://<host>/wiki/<node_token> --doc-format markdown --as {identity} --format json > "{rd}/doc_<node_token>.json"')
    info("# 子目录继续用 +node-list --parent-node-token <子节点 token>；文件名任意，脚本按内容识别。")


def ingest_lark_raw(src: dict, keywords: list[str], max_hits: int, raw_dir: Path) -> tuple[list[dict], list[str]]:
    """读取 Claude 在 shell 里拉好的 lark-cli JSON 输出。"""
    notes: list[str] = []
    nodes: dict[str, dict] = {}   # node_token -> node
    by_obj: dict[str, dict] = {}  # obj_token -> node
    docs: list[tuple[Path, dict]] = []
    roots = src.get("root_nodes") or []
    host_default = wiki_host(roots[0].get("url", "")) if roots else "feishu.cn"
    fetch_types = set(src.get("fetch_types") or ["docx"])

    for f in sorted(raw_dir.glob("*.json")):
        d = _parse_lark_output(read_text(f))
        if not d:
            notes.append(f"无法解析 {f.name}")
            continue
        if not d.get("ok", True):
            notes.append(f"{f.name}: lark-cli 返回错误 {d.get('error', {}).get('message', '')[:120]}")
            continue
        data = d.get("data", {})
        if "nodes" in data:
            for n in data["nodes"] or []:
                nodes[n.get("node_token", "")] = n
                by_obj[n.get("obj_token", "")] = n
        elif "document" in data:
            docs.append((f, data["document"]))
        elif "node_token" in data:
            nodes[data["node_token"]] = data
            by_obj[data.get("obj_token", "")] = data

    hits: list[dict] = []
    for n in nodes.values():
        ts = score_text(keywords, "", n.get("title", ""), "")
        if ts > 0 and n.get("obj_type") not in fetch_types:
            hits.append({
                "source_id": src["id"], "authority": src["authority"],
                "ref": f"https://{host_default}/wiki/{n.get('node_token', '')}",
                "title": n.get("title", ""), "version_or_date": n.get("updated_at", ""),
                "score": ts, "excerpts": [], "_body": "",
                "note": f"{n.get('obj_type')} 类型未拉正文，只登记标题",
            })

    for f, doc in docs:
        body = doc.get("content", "") or ""
        node = by_obj.get(doc.get("document_id", ""))
        m = re.search(r"doc_([A-Za-z0-9]+)", f.stem)
        node_tok = node.get("node_token") if node else (m.group(1) if m else "")
        node = node or nodes.get(node_tok, {})
        title = node.get("title", "") or f.stem
        sc = score_text(keywords, "", title, body)
        if sc <= 0:
            continue
        ver = f"revision {doc.get('revision_id', '')}".strip()
        if node.get("updated_at"):
            ver += f" · {node['updated_at']}"
        hits.append({
            "source_id": src["id"], "authority": src["authority"],
            "ref": f"https://{host_default}/wiki/{node_tok}" if node_tok else f"lark_raw/{f.name}",
            "title": title, "version_or_date": ver,
            "score": sc, "excerpts": excerpts(keywords, body), "_body": body,
        })
    if not nodes and not docs:
        notes.append(f"{raw_dir} 里没有可识别的 lark-cli 输出")
    hits.sort(key=lambda h: -h["score"])
    return hits[:max_hits], notes


def collect_lark(src: dict, keywords: list[str], max_hits: int, max_fetch: int, raw_dir: Path) -> tuple[list[dict], list[str]]:
    notes: list[str] = []
    roots = src.get("root_nodes") or []
    if not roots:
        notes.append("root_nodes 为空，未遍历飞书 Wiki")
        return [], notes

    if raw_dir.exists() and any(raw_dir.glob("*.json")):
        hits, n2 = ingest_lark_raw(src, keywords, max_hits, raw_dir)
        return hits, notes + [f"raw 方式：读取 {raw_dir}"] + n2

    identity = src.get("identity", "user")
    max_depth = int(src.get("max_depth", 3))
    max_nodes = int(src.get("max_nodes", 200))
    fetch_types = set(src.get("fetch_types") or ["docx"])

    candidates: list[dict] = []
    for r in roots:
        ref = r.get("url") or r.get("node_token") or ""
        if not ref:
            continue
        host = wiki_host(ref)
        tok = node_token_from(ref)
        got = lark_json(["wiki", "+node-get", "--node-token", tok, "--as", identity])
        if not got.get("ok"):
            err = got.get("error", {})
            notes.append(f"根节点解析失败 {ref}: {err.get('message', '')[:160]}")
            if err.get("subtype") == "token_missing" and _store_python():
                notes.append("检测到 Microsoft Store 版 Python：其子进程读不到 lark-cli 的用户令牌。请改用 raw 方式（命令见下）。")
                lark_plan(src, raw_dir)
                return [], notes
            continue
        node = got.get("data", {}).get("node") or got.get("data", {})
        space_id = str(node.get("space_id", ""))
        queue = [(node, 0)]
        seen = 0
        while queue and seen < max_nodes:
            cur, depth = queue.pop(0)
            seen += 1
            cur["_host"], cur["_depth"] = host, depth
            candidates.append(cur)
            if depth >= max_depth or not cur.get("has_child"):
                continue
            lst = lark_json(["wiki", "+node-list", "--space-id", space_id,
                             "--parent-node-token", cur.get("node_token", ""), "--page-all", "--as", identity])
            if not lst.get("ok"):
                notes.append(f"子节点列举失败 {cur.get('title', '')}: {lst.get('error', {}).get('message', '')[:160]}")
                continue
            for child in lst.get("data", {}).get("nodes", []) or []:
                queue.append((child, depth + 1))
        if seen >= max_nodes:
            notes.append(f"达到 max_nodes={max_nodes}，遍历提前停止（{r.get('label', ref)}）")

    # 先按标题打分，标题命中的优先拉正文；其余按顺序补到 max_fetch
    for c in candidates:
        c["_title_score"] = score_text(keywords, "", c.get("title", ""), "")
    candidates.sort(key=lambda c: (-c["_title_score"], c["_depth"]))

    hits: list[dict] = []
    fetched = 0
    for c in candidates:
        if fetched >= max_fetch:
            break
        url = f"https://{c['_host']}/wiki/{c.get('node_token', '')}"
        if c.get("obj_type") not in fetch_types:
            if c["_title_score"] > 0:
                hits.append({
                    "source_id": src["id"], "authority": src["authority"], "ref": url,
                    "title": c.get("title", ""), "version_or_date": c.get("updated_at", ""),
                    "score": c["_title_score"], "excerpts": [], "_body": "",
                    "note": f"{c.get('obj_type')} 类型未拉正文，只登记标题",
                })
            continue
        doc = lark_json(["docs", "+fetch", "--doc", url, "--doc-format", "markdown", "--as", identity])
        fetched += 1
        if not doc.get("ok"):
            notes.append(f"正文拉取失败 {c.get('title', '')}: {doc.get('error', {}).get('message', '')[:160]}")
            continue
        d = doc.get("data", {}).get("document", {})
        body = d.get("content", "") or ""
        sc = score_text(keywords, "", c.get("title", ""), body)
        if sc <= 0:
            continue
        ver = f"revision {d.get('revision_id', '')}".strip()
        if c.get("updated_at"):
            ver += f" · {c['updated_at']}"
        hits.append({
            "source_id": src["id"], "authority": src["authority"], "ref": url,
            "title": c.get("title", ""), "version_or_date": ver,
            "score": sc, "excerpts": excerpts(keywords, body), "_body": body,
        })
    hits.sort(key=lambda h: -h["score"])
    return hits[:max_hits], notes


# ---- xTool 内部知识库检索接口 -------------------------------------------------
# 接入说明见 references/xtool_kb_api.md。POST {base_url}/api/v1/agent/knowledge:retrieve，
# 传一句问题，返回带出处的知识片段（chunk）。令牌只从环境变量或本地密钥文件读取，绝不写进配置。

def _read_token(src: dict) -> tuple[str, str]:
    """返回 (token, 来源说明)。优先环境变量，其次 token_file。"""
    env_name = src.get("token_env", "XTOOL_KB_TOKEN")
    token = os.environ.get(env_name, "").strip()
    if token:
        return token, f"环境变量 {env_name}"
    tf = src.get("token_file")
    if tf:
        p = Path(tf)
        if not p.is_absolute():
            p = SKILL_ROOT / p
        if p.exists():
            for line in read_text(p).splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    k, v = line.split("=", 1)
                    if k.strip() == env_name:
                        return v.strip().strip('"').strip("'"), f"密钥文件 {p.name}"
                else:
                    return line, f"密钥文件 {p.name}"
    return "", f"未设置环境变量 {env_name}，也没有可用的 token_file"


def _looks_like_model(word: str) -> bool:
    """形如 F2 Ultra、M1、P2S、LM-Demo 的词才当产品型号传给接口；接口对未知值 fail-safe 忽略。"""
    return bool(re.search(r"[A-Za-z]", word)) and bool(re.search(r"\d|-", word)) and len(word) <= 24


def xtool_kb_retrieve(base_url: str, token: str, query: str, top_k: int,
                      scope: list | None, models: list[str], notes: list[str]) -> dict | None:
    url = base_url.rstrip("/") + "/api/v1/agent/knowledge:retrieve"
    body: dict = {"query": query, "top_k": top_k}
    if scope:
        body["scope"] = scope
    if models:
        body["disambiguation"] = {"product_models": models[:32]}
    import http.client

    for attempt in range(6):
        body["top_k"] = top_k
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST", headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept-Encoding": "identity",
            "User-Agent": "xtool-storyboard-collector",
        })
        try:
            with urllib.request.urlopen(req, timeout=40) as resp:
                raw = b""
                try:
                    while True:
                        chunk = resp.read(16384)
                        if not chunk:
                            break
                        raw += chunk
                except http.client.IncompleteRead as e:
                    # 本机网络对大响应不稳定：先试着解析已收到的部分，不行就缩小 top_k 重试
                    raw += e.partial or b""
                    try:
                        payload = json.loads(raw.decode("utf-8", "replace"))
                    except json.JSONDecodeError:
                        if attempt >= 2 and top_k > 3:
                            top_k = max(3, top_k // 2)
                            notes.append(f"响应被截断，top_k 降到 {top_k} 重试")
                        time.sleep(0.5 * (attempt + 1))
                        continue
                else:
                    payload = json.loads(raw.decode("utf-8", "replace"))
                if payload.get("code") != "OK":
                    notes.append(f"接口返回 code={payload.get('code')}: {payload.get('message', '')[:160]}")
                    return None
                return payload.get("data") or {}
        except urllib.error.HTTPError as e:
            msg = ""
            try:
                msg = json.loads(e.read().decode("utf-8", "replace")).get("message", "")
            except Exception:  # noqa: BLE001
                pass
            if e.code == 401:
                notes.append("401 GATEWAY_TOKEN_INVALID：令牌缺失、失效、已轮转或环境不匹配（测试令牌只能打测试环境）。请联系管理员确认。")
                return None
            if e.code == 400:
                notes.append(f"400 VALIDATION_FAILED：{msg[:160]}")
                return None
            if e.code == 503 and attempt < 3:
                time.sleep(0.5 * (2 ** attempt))
                continue
            notes.append(f"HTTP {e.code}：{msg[:160]}")
            return None
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 3:
                time.sleep(0.5 * (2 ** attempt))
                continue
            notes.append(f"网络错误：{e}")
            return None
    return None


def collect_xtool_kb(src: dict, keywords: list[str], queries: list[str], max_hits: int) -> tuple[list[dict], list[str]]:
    notes: list[str] = []
    token, how = _read_token(src)
    if not token:
        notes.append(how + "。知识库接口未启用")
        return [], notes
    base_url = src.get("base_url", "")
    if not base_url:
        notes.append("base_url 为空")
        return [], notes
    top_k = int(src.get("top_k", 10))
    scope = src.get("scope") or None
    models = list(dict.fromkeys((src.get("product_models") or []) + [k for k in keywords if _looks_like_model(k)]))
    qs = [q for q in (queries or []) if q.strip()] or [" ".join(keywords)]
    notes.append(f"令牌来自{how}；环境 {base_url}；查询 {len(qs)} 句" + (f"；判别型号 {models}" if models else ""))

    knowledge: dict[str, dict] = {}
    for q in qs:
        data = xtool_kb_retrieve(base_url, token, q, top_k, scope, models, notes)
        if data is None:
            continue
        flags = [f for f in ("degraded", "rerank_degraded", "llm_rerank_degraded") if data.get(f)]
        if flags:
            notes.append(f"「{q[:30]}」本次检索降级：{', '.join(flags)}，结果相关度可能下降")
        for r in data.get("results", []) or []:
            kid = str(r.get("knowledge_id", ""))
            if not kid:
                continue
            k = knowledge.setdefault(kid, {
                "knowledge_id": kid, "title": r.get("title", ""), "kb_name": r.get("kb_name", ""),
                "collection_path": r.get("collection_path", ""), "version_no": r.get("version_no"),
                "url": r.get("url", ""), "source_url": r.get("source_url", ""), "chunks": [], "best": 0.0,
                "queries": set(),
            })
            k["queries"].add(q)
            k["best"] = max(k["best"], float(r.get("score") or 0))
            key = (r.get("chunk_path", ""), (r.get("chunk") or "")[:80])
            if key not in {(c["path"], c["text"][:80]) for c in k["chunks"]}:
                k["chunks"].append({
                    "path": r.get("chunk_path", ""), "text": r.get("chunk", "") or "",
                    "score": float(r.get("score") or 0), "scope": r.get("content_scope", ""),
                    "truncated": bool(r.get("truncated")),
                    "images": [im.get("label", "") for im in (r.get("images") or []) if im.get("label")],
                })
        total = data.get("total")
        if total is not None:
            notes.append(f"「{q[:30]}」候选知识 {total} 篇，返回 {len(data.get('results', []) or [])} 个片段")

    hits: list[dict] = []
    for k in knowledge.values():
        ref = k["url"] or k["source_url"] or f"xtool-kb://knowledge/{k['knowledge_id']}"
        lines = [
            f"知识库：{k['kb_name']}", f"目录：{k['collection_path']}", f"发布版本：v{k['version_no']}",
            f"knowledge_id：{k['knowledge_id']}",
        ]
        if k["url"]:
            lines.append(f"门户链接：{k['url']}")
        if k["source_url"]:
            lines.append(f"来源页：{k['source_url']}")
        lines.append(f"命中查询：{'；'.join(sorted(k['queries']))}")
        lines.append("")
        for c in sorted(k["chunks"], key=lambda c: -c["score"]):
            tag = f"（{c['scope']}{'，已截断' if c['truncated'] else ''}）" if c["scope"] else ""
            lines.append(f"## {c['path'] or '（无标题路径）'}{tag}")
            lines.append(c["text"])
            if c["images"]:
                lines.append("[图片] " + "；".join(c["images"]))
            lines.append("")
        body = "\n".join(lines)
        excerpt_list = [f"{c['path']}: {c['text'][:160]}".strip(": ") for c in sorted(k["chunks"], key=lambda c: -c["score"])[:5]]
        hits.append({
            "source_id": src["id"], "authority": src["authority"], "ref": ref,
            "title": k["title"], "version_or_date": f"v{k['version_no']}",
            "score": int(round(k["best"] * 100)) + len(k["chunks"]),
            "excerpts": excerpt_list, "_body": body,
            "note": f"{k['kb_name']} / {k['collection_path']}；{len(k['chunks'])} 个片段",
        })
    hits.sort(key=lambda h: -h["score"])
    return hits[:max_hits], notes


# ---- 官网白名单 -------------------------------------------------------------
class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = 0
        self.parts: list[str] = []
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"):
            self._skip += 1
        if tag == "title":
            self._in_title = True
        if tag in ("p", "br", "li", "h1", "h2", "h3", "h4", "tr", "div"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg") and self._skip:
            self._skip -= 1
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if not self._skip:
            self.parts.append(data)


def _strip_boilerplate(body: str) -> str:
    """去掉页面里重复出现的短行（导航、页脚在服务端渲染页面里通常出现两次以上）。"""
    lines = [l.rstrip() for l in body.splitlines()]
    counts: dict[str, int] = {}
    for l in lines:
        s = l.strip()
        if s and len(s) < 40:
            counts[s] = counts.get(s, 0) + 1
    out = []
    for l in lines:
        s = l.strip()
        if s and len(s) < 40 and counts.get(s, 0) >= 2:
            continue
        out.append(l)
    return re.sub(r"\n\s*\n+", "\n", "\n".join(out)).strip()


def fetch_url(url: str) -> tuple[str, str, str, list[str]]:
    """返回 (标题, 正文, Last-Modified, 页内绝对链接列表)。"""
    import http.client

    headers = {"User-Agent": "Mozilla/5.0 (compatible; xtool-storyboard-collector)", "Accept-Encoding": "identity"}
    raw, charset, last_mod = b"", "utf-8", ""
    for attempt in range(2):
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=40) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            last_mod = resp.headers.get("Last-Modified", "")
            try:
                raw = resp.read()
                break
            except http.client.IncompleteRead as e:
                # 大页面服务端偶尔提前断开；保留已读部分，重试一次取更完整的
                if len(e.partial) > len(raw):
                    raw = e.partial
                if attempt == 1:
                    break
    text = raw.decode(charset, "replace")
    p = _TextExtractor()
    p.feed(text)
    body = _strip_boilerplate("".join(p.parts))
    from urllib.parse import urljoin

    links = []
    for href in re.findall(r'href="([^"#]+)"', text):
        absu = urljoin(url, html.unescape(href).strip())
        if not absu.startswith("http"):
            continue
        # 文章链接带的 ?from=...&url=... 只是埋点参数，去掉以便去重并避免非法字符
        if re.search(r"/article/\d+", absu) or "campaign=" in absu:
            absu = absu.split("?")[0]
        links.append(absu)
    return p.title.strip(), body, last_mod, list(dict.fromkeys(links))


def collect_web(src: dict, keywords: list[str], extra_urls: list[str], max_hits: int) -> tuple[list[dict], list[str]]:
    """只抓白名单域名。可选从种子页跟同域、匹配 follow_pattern 的链接一层（默认 /article/），
    用于 support.xtool.com 这类文章列表靠前端加载、但文章页本身服务端渲染的站点。"""
    notes: list[str] = []
    allowed = {d.lower() for d in (src.get("allowed_domains") or [])}
    urls = list(dict.fromkeys((src.get("seed_urls") or []) + extra_urls))
    if not allowed:
        notes.append("allowed_domains 为空，官网来源未启用")
        return [], notes
    follow = bool(src.get("follow_links", True))
    pattern = re.compile(src.get("follow_pattern") or r"/article/")
    max_follow = int(src.get("max_follow", 20))

    def allowed_url(u: str) -> bool:
        return urlparse(u).netloc.lower() in allowed

    seen: set[str] = set()
    queue: list[tuple[str, int]] = [(u, 0) for u in urls]
    followed = 0
    hits: list[dict] = []
    while queue:
        u, depth = queue.pop(0)
        if u in seen:
            continue
        seen.add(u)
        if not allowed_url(u):
            notes.append(f"拒绝抓取（域名不在白名单）：{u}")
            continue
        try:
            title, body, last_mod, links = fetch_url(u)
        except Exception as e:  # noqa: BLE001
            notes.append(f"抓取失败 {u}: {e}")
            continue
        if follow and depth == 0:
            for l in links:
                if allowed_url(l) and pattern.search(l) and l not in seen and followed < max_follow:
                    queue.append((l, 1))
                    followed += 1
            if followed >= max_follow:
                notes.append(f"跟链接达到 max_follow={max_follow}，其余未抓")
        sc = score_text(keywords, u, title, body)
        if sc <= 0 and depth == 1:
            continue
        hits.append({
            "source_id": src["id"], "authority": src["authority"], "ref": u,
            "title": title or u, "version_or_date": last_mod or f"抓取于 {now_iso()}",
            "score": sc, "excerpts": excerpts(keywords, body), "_body": body,
            **({"note": "种子页（列表 / 导航页），一般不作事实依据"} if depth == 0 and pattern.search(u) is None else {}),
        })
    if followed:
        notes.append(f"从种子页跟到 {followed} 个文章链接")
    hits.sort(key=lambda h: -h["score"])
    return hits[:max_hits], notes


# ---- 汇总写入 ---------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--keywords", nargs="+", required=True)
    ap.add_argument("--registry")
    ap.add_argument("--sources", help="逗号分隔的 source id，默认全部")
    ap.add_argument("--max-hits", type=int, default=20)
    ap.add_argument("--max-fetch", type=int, default=30, help="飞书最多拉多少篇正文")
    ap.add_argument("--urls", nargs="*", default=[], help="额外要抓的官网 URL（仍受白名单限制）")
    ap.add_argument("--query", nargs="*", default=[], help="给 xtool_kb_api 的自然语言问题，可多句；不给则用关键词拼接")
    ap.add_argument("--content-type", help="新建 manifest 时写入")
    ap.add_argument("--topic", help="新建 manifest 时写入")
    ap.add_argument("--lark-plan", action="store_true", help="只打印飞书 raw 方式需要执行的 lark-cli 命令")
    a = ap.parse_args(argv)

    paths = run_paths(a.run_dir)
    paths["snapshots"].mkdir(parents=True, exist_ok=True)
    registry = load_registry(a.registry)
    only = set(a.sources.split(",")) if a.sources else None
    keywords = expand_keywords(a.keywords)
    info(f"关键词（含别名）：{'、'.join(keywords)}")
    lark_raw_dir = paths["sources"] / "lark_raw"

    if a.lark_plan:
        for src in registry.get("sources", []):
            if src.get("type") == "lark_wiki":
                lark_plan(src, lark_raw_dir)
        return 0

    all_hits: list[dict] = []
    all_notes: list[str] = []
    for src in registry.get("sources", []):
        if only and src["id"] not in only:
            continue
        t = src.get("type")
        if t == "local_directory":
            hits, notes = collect_local(src, keywords, a.max_hits)
        elif t == "lark_wiki":
            hits, notes = collect_lark(src, keywords, a.max_hits, a.max_fetch, lark_raw_dir)
        elif t == "xtool_kb_api":
            hits, notes = collect_xtool_kb(src, keywords, a.query, a.max_hits)
        elif t == "web_allowlist":
            hits, notes = collect_web(src, keywords, a.urls, a.max_hits)
        elif t == "web_search":
            hits, notes = [], [f"{src['id']}：外部参考由 Claude 手工登记，authority 固定为 inspiration_only"]
        else:
            hits, notes = [], [f"{src['id']}：未知类型 {t}"]
        info(f"[{src['id']}] 命中 {len(hits)} 篇")
        all_hits.extend(hits)
        all_notes.extend(f"[{src['id']}] {n}" for n in notes)

    # 读取或新建 manifest
    if paths["manifest"].exists():
        manifest = load_json(paths["manifest"])
    else:
        cp = load_json(paths["checkpoint"]) if paths["checkpoint"].exists() else {}
        manifest = {
            "version": "1.0",
            "run_id": Path(a.run_dir).name,
            "content_type": a.content_type or cp.get("content_type", ""),
            "topic": a.topic or cp.get("topic", ""),
            "generated_at": now_iso(),
            "keywords": keywords,
            "documents": [],
            "claims": [],
            "gaps": [],
        }
        if not manifest["content_type"]:
            die("新建 manifest 需要 --content-type（或先运行 checkpoint.py init）")

    existing = {d["ref"]: d for d in manifest["documents"]}
    next_no = len(manifest["documents"]) + 1
    index_rows: list[dict] = []
    for h in all_hits:
        if h["ref"] in existing:
            doc = existing[h["ref"]]
        else:
            doc = {
                "doc_id": f"D{next_no:02d}",
                "source_id": h["source_id"],
                "authority": h["authority"],
                "ref": h["ref"],
                "title": h["title"],
                "version_or_date": h.get("version_or_date", ""),
                "retrieved_at": now_iso(),
            }
            next_no += 1
            manifest["documents"].append(doc)
            existing[h["ref"]] = doc
        body = h.get("_body", "")
        if body:
            snap = paths["snapshots"] / f"{doc['doc_id']}.txt"
            header = (f"# {doc['title']}\n# ref: {doc['ref']}\n# version_or_date: {doc['version_or_date']}\n"
                      f"# retrieved_at: {doc['retrieved_at']}\n\n")
            write_text(snap, header + body)
            doc["snapshot_path"] = f"sources/snapshots/{doc['doc_id']}.txt"
            doc["content_hash"] = sha12(body)
        if h.get("note"):
            doc["note"] = h["note"]
        index_rows.append({
            "doc_id": doc["doc_id"], "source_id": h["source_id"], "authority": h["authority"],
            "score": h["score"], "title": h["title"], "ref": h["ref"], "excerpts": h.get("excerpts", []),
        })

    manifest["keywords"] = sorted(set(manifest.get("keywords", []) + keywords))
    dump_json(paths["manifest"], manifest)
    dump_json(paths["index"], {"generated_at": now_iso(), "keywords": keywords, "hits": index_rows, "notes": all_notes})

    info("")
    info(f"{'doc_id':<7}{'authority':<17}{'score':<6}标题 / 路径")
    for r in sorted(index_rows, key=lambda r: -r["score"]):
        info(f"{r['doc_id']:<7}{r['authority']:<17}{r['score']:<6}{r['title']}  ·  {r['ref']}")
        for ex in r["excerpts"][:3]:
            info(f"{'':<30}› {ex}")
    if all_notes:
        info("")
        info("备注：")
        for n in all_notes:
            info(f"  - {n}")
    info("")
    info(f"已写入 {paths['manifest']} 与 {paths['index']}。下一步：阅读 sources/snapshots/ 下的快照，填写 claims 与 gaps。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

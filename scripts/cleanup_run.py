# -*- coding: utf-8 -*-
"""清理一个 run 目录里的资料正文快照。默认只预览，加 --apply 才真删。

用法：
  python cleanup_run.py <run_dir>                    预览：哪些快照可删、哪些被引用不能删
  python cleanup_run.py <run_dir> --unreferenced --apply   只删没有任何结论引用的文档快照
  python cleanup_run.py <run_dir> --all --apply            删全部快照与飞书原始输出，要求四阶段全部完成并确认

规则：
  - 快照按 run 隔离，本命令只处理给定 run 目录，不会碰其他 run。
  - 引用链：镜头 evidence_refs / 脚本 source_refs → claim → doc_id → snapshot_path。
    被任何 claim 引用的文档，只有在所有关卡阶段 completed 且 human_approved 后才能删。
  - 只删正文快照（sources/snapshots/*）和飞书原始输出（sources/lark_raw/*）。
    research_manifest.json 里的结论与原文摘录保留，追溯链不断。
  - 从不删除 manifest、proposal、script、scene_plan、checkpoint。
"""
from __future__ import annotations

import argparse
import shutil
import sys

from _common import STAGES, load_json, load_profiles, run_paths, info


def _gates() -> list[str]:
    return list(load_profiles().get("gates", ["proposal", "script", "scene_plan"]))


def analyse(run_dir: str) -> dict:
    p = run_paths(run_dir)
    if not p["manifest"].exists():
        return {"error": f"没有 {p['manifest']}，无从判断引用关系，不清理"}
    manifest = load_json(p["manifest"])
    docs = {d["doc_id"]: d for d in manifest.get("documents", [])}
    claims = {c["id"]: c for c in manifest.get("claims", [])}

    # 哪些 claim 被脚本 / 分镜引用；没有脚本分镜时，所有 claim 都视为「可能被引用」
    referenced_claims: set[str] = set()
    downstream_exists = False
    if p["script_json"].exists():
        downstream_exists = True
        for s in load_json(p["script_json"]).get("sections", []):
            referenced_claims.update(s.get("source_refs", []))
    if p["scene_json"].exists():
        downstream_exists = True
        for sh in load_json(p["scene_json"]).get("shots", []):
            referenced_claims.update(sh.get("evidence_refs", []))
    if not downstream_exists:
        referenced_claims = set(claims)

    # claim 引用的文档 ∪ 所有 claim 直接引用的文档（结论本身也算引用，哪怕镜头还没排）
    referenced_docs = {claims[c]["doc_id"] for c in referenced_claims if c in claims}
    referenced_docs |= {c["doc_id"] for c in claims.values()}

    stage_ok = False
    stages = {}
    if p["checkpoint"].exists():
        cp = load_json(p["checkpoint"])
        stages = cp.get("stages", {})
        gates = _gates()
        stage_ok = all(stages.get(s, {}).get("status") == "completed" for s in STAGES) and all(
            stages.get(g, {}).get("human_approved") for g in gates
        )

    snaps = sorted(p["snapshots"].glob("*")) if p["snapshots"].exists() else []
    raw = sorted((p["sources"] / "lark_raw").glob("*")) if (p["sources"] / "lark_raw").exists() else []
    snap_by_doc = {}
    for d in docs.values():
        sp = d.get("snapshot_path")
        if sp:
            snap_by_doc[d["doc_id"]] = p["root"] / sp

    unreferenced = [snap_by_doc[d] for d in docs if d not in referenced_docs and d in snap_by_doc and snap_by_doc[d].exists()]
    referenced = [snap_by_doc[d] for d in docs if d in referenced_docs and d in snap_by_doc and snap_by_doc[d].exists()]
    orphan = [s for s in snaps if s not in set(snap_by_doc.values())]
    return {
        "docs": docs, "referenced_docs": referenced_docs, "unreferenced": unreferenced,
        "referenced": referenced, "orphan": orphan, "raw": raw, "stage_ok": stage_ok, "stages": stages,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--unreferenced", action="store_true", help="只删没有结论引用的文档快照")
    g.add_argument("--all", action="store_true", help="删全部快照与飞书原始输出（需四阶段完成并确认）")
    ap.add_argument("--apply", action="store_true", help="真正删除；不加只预览")
    a = ap.parse_args(argv)

    r = analyse(a.run_dir)
    if "error" in r:
        info(f"[错误] {r['error']}")
        return 2

    info(f"文档 {len(r['docs'])} 篇：被引用 {len(r['referenced_docs'])} 篇，未引用且有快照 {len(r['unreferenced'])} 篇，无主快照 {len(r['orphan'])} 个，飞书原始文件 {len(r['raw'])} 个")
    info("阶段状态：" + "，".join(f"{s}={r['stages'].get(s, {}).get('status', '?')}" for s in STAGES))
    info("全部完成并确认：" + ("是" if r["stage_ok"] else "否"))

    to_delete: list = []
    if a.all:
        if not r["stage_ok"]:
            info("[拒绝] 还有阶段未完成或未确认，被引用的快照不能删。可先用 --unreferenced。")
            return 1
        to_delete = r["referenced"] + r["unreferenced"] + r["orphan"] + r["raw"]
        mode = "全部快照与飞书原始输出"
    else:
        to_delete = r["unreferenced"] + r["orphan"]
        mode = "未引用的文档快照与无主快照"

    info("")
    info(f"将清理（{mode}）：{len(to_delete)} 项")
    for f in to_delete:
        info(f"  - {f.relative_to(run_paths(a.run_dir)['root'])}")
    if not a.all and r["referenced"]:
        info(f"保留（被引用）：{len(r['referenced'])} 项")

    if not a.apply:
        info("")
        info("预览模式，未删除。确认后加 --apply。")
        return 0
    n = 0
    for f in to_delete:
        if f.is_dir():
            shutil.rmtree(f, ignore_errors=True)
        elif f.exists():
            f.unlink()
        n += 1
    info(f"已删除 {n} 项。research_manifest.json 中的结论与原文摘录保留。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

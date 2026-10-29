# -*- coding: utf-8 -*-
"""把 script.json 渲染为 script.md。脚本正文只维护 JSON 一份，避免两处改不同步。

用法：python export_script.py <run_dir>
"""
from __future__ import annotations

import argparse
import sys

from _common import ds, fmt_s, fmt_tc, group_pending, has_voiceover, subtitle_text, writing_style_summary, load_json, run_paths, write_text, info


def render(script: dict, claims: dict, style_context: dict | None = None) -> str:
    pending = group_pending(script["sections"], "id")
    pending_by_section = {s["id"]: [item["id"] for item in pending if s["id"] in item["item_ids"]]
                          for s in script["sections"]}
    L = [f"# {script['title']} · 脚本", ""]
    L.append(f"内容类型：{script['content_type']} ｜ 目标时长：{fmt_s(script['target_duration_s'])}s ｜ 段落数：{len(script['sections'])} ｜ run：{script['run_id']}")
    L.append("")
    L.append("表达风格：" + writing_style_summary(script["content_type"], style_context or {}, script))
    L.append("")
    if pending:
        L.append(f"执行准备：待确认稿，脚本列有 {len(pending)} 项未决事项（已归并，见文末汇总）；内容确认不代表相关工艺已验证。")
        L.append("")
    if script.get("global_safety_note"):
        L.append(f"> ⚠ **全片安全提示 / 停止条件**：{script['global_safety_note']}")
        L.append("")
    L.append("## 时间表")
    L.append("")
    L.append("| 段落 | 时间码 | 时长 | 标题 | 依据 |")
    L.append("|---|---|---|---|---|")
    for s in sorted(script["sections"], key=lambda x: ds(x["start_s"])):
        dur = (ds(s["end_s"]) - ds(s["start_s"])) / 10
        refs = ", ".join(s.get("source_refs", [])) or ("无产品事实" if s.get("fact_free") else "")
        L.append(f"| {s['id']} | {fmt_tc(s['start_s'])}–{fmt_tc(s['end_s'])} | {dur:g}s | {s['title']} | {refs} |")
    L.append("")
    L.append("## 分段")
    L.append("")
    for s in sorted(script["sections"], key=lambda x: ds(x["start_s"])):
        dur = (ds(s["end_s"]) - ds(s["start_s"])) / 10
        L.append(f"### {s['id']} {s['title']}　`{fmt_tc(s['start_s'])}–{fmt_tc(s['end_s'])}` · {dur:g}s")
        L.append("")
        L.append("| | |")
        L.append("|---|---|")
        nar = s.get("narration") or {}
        ost = s.get("on_screen_text") or {}
        sub = subtitle_text(s, "narration")
        voiced = has_voiceover(s, "narration")
        same = voiced and all(nar.get(lang, "").strip() == sub[lang].strip() for lang in ("zh", "en"))
        fields = [("口播 / 字幕", sub)] if same else (
            [("口播", nar), ("字幕", sub)] if voiced else [("字幕", sub)]
        )
        for label, content in fields:
            for lang, name in (("en", "EN"), ("zh", "中文")):
                if content.get(lang):
                    L.append(f"| **{label} {name}** | {_c(content[lang])} |")
        L.append(f"| **屏幕文字 EN** | {_c(ost.get('en', '')) or '（无）'} |")
        L.append(f"| **屏幕文字 中文** | {_c(ost.get('zh', '')) or '（无）'} |")
        L.append(f"| **演示动作** | {_c(s['action'])} |")
        L.append(f"| **预期结果** | {_c(s['expected_result'])} |")
        if s.get("risk_note"):
            L.append(f"| **⚠ 风险 / 停止条件** | {_c(s['risk_note'])} |")
        refs = s.get("source_refs", [])
        if refs:
            items = []
            for r in refs:
                c = claims.get(r.split(".")[0])
                if c and "." in r:
                    st = next((x for x in c.get("steps") or [] if x["step"] == r), None)
                    items.append(f"{r}：{st['text'] if st else '（无此步）'}（{c['source_ref']}）")
                elif c:
                    tag = "" if c["status"] == "confirmed" else "【待确认】"
                    items.append(f"{r}{tag}：{c['claim']}（{c['source_ref']}）")
                else:
                    items.append(f"{r}（manifest 中不存在）")
            L.append(f"| **资料依据** | {_c(chr(10).join(items))} |")
        else:
            L.append("| **资料依据** | 本段不含产品事实 |")
        if s.get("pending_items"):
            L.append(f"| **待确认** | {'、'.join(pending_by_section[s['id']])}（见文末汇总） |")
        L.append("")
    if pending:
        L += ["## 待确认项（阻碍执行的未知项）", "", "| 编号 | 适用段落 | 待确认内容 |", "|---|---|---|"]
        for item in pending:
            L.append(f"| {item['id']} | {', '.join(item['item_ids'])} | {_c(item['text'])} |")
        L.append("")
    voiced = any(has_voiceover(s, "narration") for s in script["sections"])
    transcript = [(s, (s.get("narration") or {}) if voiced else subtitle_text(s, "narration"))
                  for s in sorted(script["sections"], key=lambda x: ds(x["start_s"]))]
    if any(text.get("en") for _, text in transcript):
        L.append("## 英文口播全文（配音稿）" if voiced else "## 英文字幕全文")
        L.append("")
        for s, text in transcript:
            if text.get("en"):
                L.append(f"**{s['id']}** `{fmt_tc(s['start_s'])}` {text['en']}")
                L.append("")
    total = sum(ds(s["end_s"]) - ds(s["start_s"]) for s in script["sections"]) / 10
    L.append(f"合计 {total:g}s ／ 目标 {fmt_s(script['target_duration_s'])}s")
    L.append("")
    return "\n".join(L)


def _c(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\r", "").replace("\n", "<br>").strip()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run_dir")
    a = ap.parse_args(argv)
    p = run_paths(a.run_dir)
    if not p["script_json"].exists():
        info(f"[错误] 找不到 {p['script_json']}")
        return 2
    script = load_json(p["script_json"])
    claims = {}
    if p["manifest"].exists():
        claims = {c["id"]: c for c in load_json(p["manifest"]).get("claims", [])}
    proposal = load_json(p["proposal_json"]) if p["proposal_json"].exists() else {}
    write_text(p["script_md"], render(script, claims, proposal))
    info(f"已导出 {p['script_md']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

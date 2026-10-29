# -*- coding: utf-8 -*-
"""把 scene_plan.json 导出为人可读的 scene_plan.md 分镜表和 scene_plan.csv。

用法：python export_scene_plan.py <run_dir> [--no-csv]

CSV 用 utf-8-sig 编码，Excel 直接打开不乱码。
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from urllib.parse import quote

from _common import ds, fmt_s, fmt_tc, group_pending, has_voiceover, subtitle_text, writing_style_summary, load_json, run_paths, write_text, info

MODE_LABEL = {
    "shoot": "shoot 实拍",
    "screen_recording": "screen_recording 录屏",
    "reuse": "reuse 复用",
    "composite": "composite 合成",
}

# Markdown：口播与相同字幕合并展示，特殊音效和屏幕文字各自独立。
COLUMNS = ["镜号", "成片时间码", "镜头目的", "画面与动作", "参考画面", "拍摄方式",
           "口播 / 字幕", "屏幕文字", "特殊音效", "material_mode", "素材需求", "资料依据", "待确认项"]

# CSV：把双语、建议、拍摄方式拆成独立列，方便表格软件筛选
CSV_COLUMNS = ["镜号", "成片时间码", "镜头目的", "画面与动作", "参考画面路径", "参考画面说明", "参考画面来源",
               "相机位置", "画框", "焦点", "运镜与起落",
               "口播_EN", "口播_中文", "字幕_EN", "字幕_中文", "特殊音效", "屏幕文字_EN", "屏幕文字_中文", "屏幕文字建议",
               "material_mode", "素材需求", "资料依据", "待确认项"]


def shooting_cell(sh: dict) -> str:
    st = sh.get("shooting")
    if st:
        return "\n".join([f"相机位置：{st.get('position', '')}", f"画框：{st.get('frame', '')}",
                          f"焦点：{st.get('focus', '')}", f"运镜与起落：{st.get('movement', '')}"])
    return sh.get("camera", "")


def reference_image_cell(sh: dict) -> str:
    parts = []
    for i, ref in enumerate(sh.get("reference_images", []), 1):
        path = quote(ref["path"], safe="/")
        label = f"参考画面 {i}"
        detail = ref["note"]
        if ref.get("source_timecode"):
            detail += f"（原片 {ref['source_timecode']}）"
        parts.append(f"![{label}]({path})<br>{detail}<br>来源：{ref['source']}")
    return "<br>".join(parts)


def cell(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\r", "").replace("\n", "<br>").strip()


def voice_cell(sh: dict) -> str:
    vo = sh.get("voiceover") or {}
    sub = subtitle_text(sh)
    parts = []
    same = has_voiceover(sh) and all(vo.get(lang, "").strip() == sub[lang].strip() for lang in ("zh", "en"))
    fields = [("口播 / 字幕", sub)] if same else (
        [("口播", vo), ("字幕", sub)] if has_voiceover(sh) else [("字幕", sub)]
    )
    for label, content in fields:
        for lang, name in (("en", "EN"), ("zh", "中")):
            if content.get(lang):
                parts.append(f"{label} {name}: {content[lang]}")
    return "\n".join(parts)


def markdown_columns(scene: dict) -> list[str]:
    voiced = any(has_voiceover(sh) for sh in scene["shots"])
    return ["字幕" if c == "口播 / 字幕" and not voiced else c for c in COLUMNS]


def csv_columns(scene: dict) -> list[str]:
    voiced = any(has_voiceover(sh) for sh in scene["shots"])
    return [c for c in CSV_COLUMNS if voiced or c not in ("口播_EN", "口播_中文")]


def text_suggestion(ost: dict) -> str:
    items = [("类型: " + ost["kind"]) if ost.get("kind") else None, ost.get("color"), ost.get("position"), ost.get("size"), ost.get("effect")]
    return " · ".join(x for x in items if x)


def screen_text_cell(sh: dict) -> str:
    ost = sh.get("on_screen_text") or {}
    parts = []
    if ost.get("en"):
        parts.append(f"EN: {ost['en']}")
    if ost.get("zh"):
        parts.append(f"中: {ost['zh']}")
    sug = text_suggestion(ost)
    if sug and (ost.get("en") or ost.get("zh")):
        parts.append(f"建议: {sug}")
    return "\n".join(parts)


def material_cell(sh: dict) -> str:
    parts = [sh.get("material_needs", "")]
    sr = sh.get("screen_recording")
    if sr:
        parts.append(f"软件：{sr.get('software', '')}")
        parts.append("步骤：" + "；".join(f"{i + 1}. {s}" for i, s in enumerate(sr.get("steps", []))))
        parts.append(f"预期界面：{sr.get('expected_ui_result', '')}")
        if sr.get("speed"):
            parts.append(f"速度：{sr['speed']}")
        if sr.get("callouts"):
            parts.append("标注：" + "、".join(sr["callouts"]))
    if sh.get("reuse_asset_id"):
        parts.append(f"复用资产：{sh['reuse_asset_id']}")
    return "\n".join(x for x in parts if x)


def find_step(ref: str, claims: dict):
    """C36.3 -> (claim, step)；C36 -> (claim, None)"""
    c = claims.get(ref.split(".")[0])
    if not c:
        return None, None
    if "." in ref:
        for st in c.get("steps") or []:
            if st["step"] == ref:
                return c, st
        return c, {"step": ref, "text": "（结论里没有这一步）"}
    return c, None


def evidence_cell(sh: dict, claims: dict) -> str:
    refs = sh.get("evidence_refs", [])
    if not refs:
        return f"（无产品事实）{sh.get('evidence_note', '')}".strip()
    out = []
    for r in refs:
        c, st = find_step(r, claims)
        if not c:
            out.append(f"{r}（manifest 中不存在）")
            continue
        tag = "" if c["status"] == "confirmed" else "【待确认】"
        if st:
            out.append(f"{r}{tag} {st['text']}")
        else:
            out.append(f"{r}{tag} {c['claim'][:40]}{'…' if len(c['claim']) > 40 else ''}")
    return "\n".join(out)


def build_rows(scene: dict, claims: dict) -> list[dict]:
    rows = []
    for sh in sorted(scene["shots"], key=lambda s: ds(s["start_s"])):
        dur = (ds(sh["end_s"]) - ds(sh["start_s"])) / 10
        rows.append({
            "镜号": sh["shot_id"],
            "成片时间码": f"{fmt_tc(sh['start_s'])}–{fmt_tc(sh['end_s'])} ({dur:g}s)",
            "镜头目的": sh["purpose"],
            "画面与动作": sh["visual_action"],
            "参考画面": reference_image_cell(sh),
            "参考画面路径": "\n".join(ref["path"] for ref in sh.get("reference_images", [])),
            "参考画面说明": "\n".join(ref["note"] for ref in sh.get("reference_images", [])),
            "参考画面来源": "\n".join(ref["source"] + (f" @ {ref['source_timecode']}" if ref.get("source_timecode") else "") for ref in sh.get("reference_images", [])),
            "拍摄方式": shooting_cell(sh),
            "相机位置": (sh.get("shooting") or {}).get("position", sh.get("camera", "")),
            "画框": (sh.get("shooting") or {}).get("frame", ""),
            "焦点": (sh.get("shooting") or {}).get("focus", ""),
            "运镜与起落": (sh.get("shooting") or {}).get("movement", ""),
            "口播 / 字幕": voice_cell(sh),
            "字幕": voice_cell(sh),
            "屏幕文字": screen_text_cell(sh),
            "口播_EN": (sh.get("voiceover") or {}).get("en", ""),
            "口播_中文": (sh.get("voiceover") or {}).get("zh", ""),
            "字幕_EN": subtitle_text(sh)["en"],
            "字幕_中文": subtitle_text(sh)["zh"],
            "特殊音效": sh.get("sfx", ""),
            "屏幕文字_EN": (sh.get("on_screen_text") or {}).get("en", ""),
            "屏幕文字_中文": (sh.get("on_screen_text") or {}).get("zh", ""),
            "屏幕文字建议": text_suggestion(sh.get("on_screen_text") or {}),
            "material_mode": sh["material_mode"],
            "素材需求": material_cell(sh),
            "资料依据": evidence_cell(sh, claims),
            "待确认项": "\n".join(sh.get("pending_items", [])),
            "_section": sh["section_id"],
        })
    return rows


def render_md(scene: dict, rows: list[dict], claims: dict, style_context: dict | None = None) -> str:
    total = scene["target_duration_s"]
    pending = group_pending(scene["shots"], "shot_id")
    pending_by_shot: dict[str, list[str]] = defaultdict(list)
    for item in pending:
        for sid in item["item_ids"]:
            pending_by_shot[sid].append(item["id"])
    lines = [f"# {scene['title']} · 分镜与素材需求表", ""]
    lines.append(f"内容类型：{scene['content_type']} ｜ 成片时长：{fmt_s(total)}s ｜ 镜头数：{len(rows)} ｜ run：{scene['run_id']}")
    lines.append("")
    lines.append("表达风格：" + writing_style_summary(scene["content_type"], style_context or {}, scene))
    lines.append("")
    if pending:
        lines.append(f"执行准备：待确认稿，分镜列有 {len(pending)} 项未决事项（已归并，见表后汇总）；分镜确认不解除这些事项。")
        lines.append("")
    if scene.get("global_notes"):
        lines.append("## 全片通用要求")
        lines.append("")
        for n in scene["global_notes"]:
            lines.append(f"- {n}")
        lines.append("")
    lines.append("## 分镜表")
    lines.append("")
    columns = markdown_columns(scene)
    lines.append("| " + " | ".join(columns) + " |")
    lines.append("|" + "|".join("---" for _ in columns) + "|")
    for r in rows:
        lines.append("| " + " | ".join(cell("、".join(pending_by_shot[r["镜号"]])) if c == "待确认项" else cell(str(r[c])) for c in columns) + " |")
    lines.append("")

    mode_seconds: dict[str, int] = defaultdict(int)
    for sh in scene["shots"]:
        mode_seconds[sh["material_mode"]] += ds(sh["end_s"]) - ds(sh["start_s"])
    voiced = any(has_voiceover(sh) for sh in scene["shots"])
    transcript = [(sh, (sh.get("voiceover") or {}) if voiced else subtitle_text(sh))
                  for sh in sorted(scene["shots"], key=lambda s: ds(s["start_s"]))]
    if any(t.get("en") or t.get("zh") for _, t in transcript):
        lines.append("## 口播全文（配音稿）" if voiced else "## 字幕全文")
        lines.append("")
        lines.append("| 镜号 | EN | 中文 |")
        lines.append("|---|---|---|")
        for sh, text in transcript:
            if text.get("en") or text.get("zh"):
                lines.append(f"| {sh['shot_id']} | {cell(text.get('en', ''))} | {cell(text.get('zh', ''))} |")
        lines.append("")
    lines.append("## 素材需求汇总")
    lines.append("")
    lines.append("| material_mode | 镜头数 | 时长 | 占比 |")
    lines.append("|---|---|---|---|")
    for m in ("shoot", "screen_recording", "reuse", "composite"):
        n = sum(1 for sh in scene["shots"] if sh["material_mode"] == m)
        sec = mode_seconds.get(m, 0)
        lines.append(f"| {MODE_LABEL[m]} | {n} | {sec / 10:g}s | {sec / ds(total):.0%} |")
    lines.append("")

    lines.append("## 待确认项（阻碍执行的未知项）")
    lines.append("")
    if pending:
        lines += ["表内编号对应下列事项；仅适用于列出的镜头。CSV 保留逐镜原文，便于独立筛选。", "",
                  "| 编号 | 适用镜号 | 待确认内容 |", "|---|---|---|"]
        for item in pending:
            lines.append(f"| {item['id']} | {', '.join(item['item_ids'])} | {cell(item['text'])} |")
    else:
        lines.append("无。")
    lines.append("")
    if scene.get("skipped_steps"):
        lines.append("## 明确不拍的步骤")
        lines.append("")
        for s in scene["skipped_steps"]:
            c, st = find_step(s["step"], claims)
            lines.append(f"- {s['step']} {st['text'] if st else ''}：{s['reason']}")
        lines.append("")

    lines.append("## 资料依据索引")
    lines.append("")
    used_refs = {r for sh in scene["shots"] for r in sh.get("evidence_refs", [])}
    parents = sorted({r.split(".")[0] for r in used_refs}, key=lambda x: int(x[1:]))
    if parents:
        lines.append("| claim | 结论 / 步骤 | 来源 | 权威 | 状态 | 引用镜头 |")
        lines.append("|---|---|---|---|---|---|")
        shots_by_ref: dict[str, list[str]] = {}
        for sh in scene["shots"]:
            for r in sh.get("evidence_refs", []):
                shots_by_ref.setdefault(r, []).append(sh["shot_id"])
        for pid in parents:
            c = claims.get(pid)
            if not c:
                lines.append(f"| {pid} | （manifest 中不存在） | | | | |")
                continue
            direct = ", ".join(shots_by_ref.get(pid, []))
            lines.append(f"| **{pid}** | {cell(c['claim'])} | {cell(c['source_ref'])} | {c['authority']} | {c['status']} | {direct} |")
            for st in c.get("steps") or []:
                sid = st["step"]
                if sid in used_refs or sid in {s["step"] for s in scene.get("skipped_steps", [])}:
                    where = ", ".join(shots_by_ref.get(sid, [])) or "（跳过）"
                    lines.append(f"| {sid} | {cell(st['text'])}{'<br><sub>' + cell(st['excerpt']) + '</sub>' if st.get('excerpt') else ''} | | | | {where} |")
    else:
        lines.append("无。")
    lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--no-csv", action="store_true")
    a = ap.parse_args(argv)
    p = run_paths(a.run_dir)
    if not p["scene_json"].exists():
        info(f"[错误] 找不到 {p['scene_json']}")
        return 2
    scene = load_json(p["scene_json"])
    claims = {}
    if p["manifest"].exists():
        claims = {c["id"]: c for c in load_json(p["manifest"]).get("claims", [])}
    rows = build_rows(scene, claims)
    proposal = load_json(p["proposal_json"]) if p["proposal_json"].exists() else {}
    write_text(p["scene_md"], render_md(scene, rows, claims, proposal))
    info(f"已导出 {p['scene_md']}")
    if not a.no_csv:
        with open(p["scene_csv"], "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=csv_columns(scene), extrasaction="ignore")
            w.writeheader()
            for r in rows:
                w.writerow(r)
        info(f"已导出 {p['scene_csv']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

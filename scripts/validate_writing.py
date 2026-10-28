# -*- coding: utf-8 -*-
"""检查表达风格设置与英文文字负担，输出 writing_review.md。

用法：python validate_writing.py <run_dir>
密度问题只给修改提示；格式、风格设置或配置错误返回非零。不自动改稿。
"""
from __future__ import annotations

import argparse
import re
from itertools import groupby

from _common import (
    ds, fmt_s, info, load_json, load_writing_profiles, resolve_writing_style,
    run_paths, subtitle_text, validate_schema, write_text, writing_style_summary,
)


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9]+(?:['’\-][A-Za-z0-9]+)*%?", text))


def density_factor(text: str, screen_recording: bool, limits: dict) -> float:
    factors = [1.0]
    if screen_recording:
        factors.append(limits["screen_recording_factor"])
    if len(re.findall(r"\d+(?:[.,]\d+)?", text)) >= 2:
        factors.append(limits["numeric_detail_factor"])
    return min(factors)


def subtitle_spans(shots: list[dict]) -> list[dict]:
    """同段落相邻镜头持续显示同一句英文字幕时，只按一次连续阅读计算。"""
    spans: list[dict] = []
    for shot in sorted(shots, key=lambda s: ds(s["start_s"])):
        text = clean_text(subtitle_text(shot)["en"])
        if not text:
            continue
        if spans and spans[-1]["text"] == text and spans[-1]["section_id"] == shot["section_id"] \
                and ds(spans[-1]["end_s"]) == ds(shot["start_s"]):
            spans[-1]["end_s"] = shot["end_s"]
            spans[-1]["ids"].append(shot["shot_id"])
            spans[-1]["screen_recording"] |= shot["material_mode"] == "screen_recording"
        else:
            spans.append({"text": text, "section_id": shot["section_id"], "start_s": shot["start_s"],
                          "end_s": shot["end_s"], "ids": [shot["shot_id"]],
                          "screen_recording": shot["material_mode"] == "screen_recording"})
    return spans


def review(script: dict | None, scene: dict | None, limits: dict) -> list[str]:
    notes: list[str] = []
    shots = (scene or {}).get("shots", [])
    screen_sections = {s["section_id"] for s in shots if s["material_mode"] == "screen_recording"}

    def voice_note(label: str, text: str, seconds: float, screen_recording: bool) -> None:
        text = clean_text(text)
        if not text:
            return
        if seconds <= 0:
            notes.append(f"{label}：有效口播时长需大于 0，先修正时间再估算语速。")
            return
        count = word_count(text)
        limit = limits["voiceover_wpm"] * density_factor(text, screen_recording, limits)
        rate = count * 60 / seconds
        if rate > limit:
            notes.append(f"{label}：{count} 个英文词 / {fmt_s(seconds)} 秒，估算 {rate:.0f} 词/分钟，"
                         f"高于当前参考 {limit:.0f}。精简措辞或调整分句；如信息需完整保留，"
                         f"讲解可跨镜头延续，估算至少需 {count * 60 / limit:.1f} 秒，并复核总时长。")

    if script:
        for section in script["sections"]:
            voice_note(f"口播 {section['id']}", (section.get("narration") or {}).get("en", ""),
                       section["end_s"] - section["start_s"], section["id"] in screen_sections)
    else:
        ordered = sorted(shots, key=lambda s: ds(s["start_s"]))
        for section_id, items in groupby(ordered, key=lambda s: s["section_id"]):
            group = list(items)
            voice_note(f"口播镜头组 {section_id}", " ".join((s.get("voiceover") or {}).get("en", "") for s in group),
                       sum(s["end_s"] - s["start_s"] for s in group),
                       any(s["material_mode"] == "screen_recording" for s in group))

    spans = subtitle_spans(shots) if scene else [
        {"text": clean_text(subtitle_text(s, "narration")["en"]), "start_s": s["start_s"],
         "end_s": s["end_s"], "ids": [s["id"]], "screen_recording": False}
        for s in (script or {}).get("sections", [])
    ]
    for span in spans:
        text = span["text"]
        if not text:
            continue
        seconds = span["end_s"] - span["start_s"]
        label = "字幕 " + ", ".join(span["ids"])
        if seconds <= 0:
            notes.append(f"{label}：有效显示时长需大于 0，先修正时间再估算阅读量。")
            continue
        limit = limits["subtitle_cps"] * density_factor(text, span["screen_recording"], limits)
        rate = len(text) / seconds
        if rate > limit:
            notes.append(f"{label}：{len(text)} 个英文字符 / {fmt_s(seconds)} 秒，估算 {rate:.1f} 字符/秒，"
                         f"高于当前参考 {limit:.1f}。精简或拆分字幕并分配显示时段；"
                         f"保留全文估算至少需 {len(text) / limit:.1f} 秒。不要为缩短文字删掉关键步骤或条件。")

    items = shots if scene else (script or {}).get("sections", [])
    for item in items:
        screen = item.get("on_screen_text") or {}
        text = clean_text(screen.get("en", ""))
        if not text:
            continue  # 没有必要提醒点的画面允许留空，不设屏幕文字覆盖要求。
        by_kind = [limits["screen_text_by_kind"][kind] for kind in re.split(r"\s*\+\s*", screen.get("kind", "").strip())
                   if kind in limits["screen_text_by_kind"]]
        max_words = max((v["max_words"] for v in by_kind), default=limits["screen_text_max_words"])
        max_chars = max((v["max_chars"] for v in by_kind), default=limits["screen_text_max_chars"])
        if word_count(text) > max_words or len(text) > max_chars:
            label = item.get("shot_id", item.get("id", ""))
            notes.append(f"屏幕文字 {label}：{word_count(text)} 词 / {len(text)} 字符，超过当前短提示参考"
                         f"（{max_words} 词 / {max_chars} 字符）。确认该画面是否确需高亮信息点；"
                         "需要时保留短标题、动作句或关键词，完整解释移至口播/字幕。"
                         "准确的界面名、参数与单位有保留需要时人工判断，不机械截字。")
    return notes


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run_dir")
    args = ap.parse_args(argv)
    paths = run_paths(args.run_dir)
    objects = {name: load_json(paths[key]) for name, key in (
        ("proposal", "proposal_json"), ("script", "script_json"), ("scene_plan", "scene_json")
    ) if paths[key].exists()}
    if not objects:
        info("[错误] 没有可检查的方案、脚本或分镜。")
        return 2
    errors = [f"{name}: {error}" for name, obj in objects.items() for error in validate_schema(obj, name)]
    if errors:
        for error in errors:
            info(f"[错误] {error}")
        return 1
    config = load_writing_profiles()
    limits = config["review_limits"]
    for key in ("voiceover_wpm", "subtitle_cps", "screen_recording_factor", "numeric_detail_factor",
                "screen_text_max_words", "screen_text_max_chars"):
        if not isinstance(limits[key], (int, float)) or limits[key] <= 0:
            errors.append(f"writing_profiles: {key} 必须为正数")
    for name, obj in objects.items():
        style = obj.get("writing_style")
        if isinstance(style, dict) and style and style.get("preset") not in config["styles"]:
            errors.append(f"{name}: 未知表达风格 {style.get('preset')}")
    explicit = [obj["writing_style"] for obj in objects.values() if isinstance(obj.get("writing_style"), dict)]
    signatures = {(style.get("preset"), style.get("notes", "").strip()) for style in explicit}
    if len(signatures) > 1:
        errors.append("writing_style 不一致：方案、脚本与分镜应沿用同一设置")
    if errors:
        for error in errors:
            info(f"[错误] {error}")
        return 1
    first = next(iter(objects.values()))
    style = resolve_writing_style(first["content_type"], *objects.values())
    notes = review(objects.get("script"), objects.get("scene_plan"), limits)
    summary = writing_style_summary(first["content_type"], {"writing_style": style})
    lines = ["# 表达风格与文字负担检查", "", f"表达风格：{summary}", "",
             "按英文成片稿估算；参考值为可配置的内部起始值，不是实测或硬性验收标准。密度提示不阻止导出、不自动改稿。", "",
             "## 修改提示", ""]
    lines += [f"- {note}" for note in notes] if notes else ["未发现超出当前参考范围的文字负担。仍需结合实际配音、术语和操作复杂度审阅。"]
    write_text(paths["writing_review"], "\n".join(lines) + "\n")
    info(f"表达风格：{summary}")
    for note in notes:
        info(f"[提示] {note}")
    info(f"文字检查完成：{len(notes)} 条提示；报告 {paths['writing_review']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

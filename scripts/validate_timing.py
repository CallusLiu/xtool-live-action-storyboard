# -*- coding: utf-8 -*-
"""校验 proposal.json / script.json / scene_plan.json 的时长、连续性、引用与素材模式。

用法：python validate_timing.py <run_dir>

检查项：
  proposal   outline 时长之和 == target；material_mix 四项之和 ≈ 1。
  script     段落从 0 开始、首尾相接、总和 == target；
             每段 source_refs 指向存在的 claim；无引用则必须 fact_free=true；
             引用了 pending claim 的段落必须写 pending_items；
             需要安全提示的内容类型必须有 global_safety_note。
  scene_plan 镜头从 0 开始、首尾相接、总和 == target；
             镜号唯一；section_id 存在且镜头时间落在该段落内；
             每镜头恰好一个 material_mode（枚举保证）；
             screen_recording 必须带 steps 与 expected_ui_result；
             reuse 应带 reuse_asset_id；
             evidence_refs 指向存在的 claim；为空必须写 evidence_note；
             引用 pending claim 的镜头必须写 pending_items。
  三份文件的 target_duration_s 必须一致；同一 run 的 content_type 必须一致。
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

from _common import (
    ds,
    fmt_s,
    fmt_tc,
    has_voiceover,
    load_json,
    load_profiles,
    run_paths,
    validate_schema,
    info,
)


def resolve_ref(ref: str, claims: dict) -> tuple[dict | None, dict | None, str]:
    """把 C36 或 C36.3 解析成 (claim, step, 错误)。step 为 None 表示引用整条。"""
    parent = ref.split(".")[0]
    c = claims.get(parent)
    if not c:
        return None, None, f"{ref} 在 research_manifest 中不存在"
    if "." in ref:
        for st in c.get("steps") or []:
            if st["step"] == ref:
                return c, st, ""
        return c, None, f"{ref}：结论 {parent} 没有这一步"
    return c, None, ""


def check_sequence(items: list[dict], target: float, label: str, id_key: str) -> list[str]:
    errs: list[str] = []
    if not items:
        return [f"{label}: 为空"]
    items = sorted(items, key=lambda x: ds(x["start_s"]))
    if ds(items[0]["start_s"]) != 0:
        errs.append(f"{label}: 第一项 {items[0][id_key]} 应从 0 开始，实际 {fmt_s(items[0]['start_s'])}")
    total = 0
    for i, it in enumerate(items):
        s, e = ds(it["start_s"]), ds(it["end_s"])
        if e <= s:
            errs.append(f"{label}: {it[id_key]} 结束时间 {fmt_s(it['end_s'])} 不大于开始时间 {fmt_s(it['start_s'])}")
        total += max(e - s, 0)
        if i > 0:
            prev = items[i - 1]
            if ds(prev["end_s"]) != s:
                errs.append(f"{label}: {prev[id_key]} 结束于 {fmt_s(prev['end_s'])}，但 {it[id_key]} 开始于 {fmt_s(it['start_s'])}，不衔接")
    if total != ds(target):
        errs.append(f"{label}: 时长合计 {total / 10:g}s ≠ 目标 {target:g}s（差 {(total - ds(target)) / 10:+g}s）")
    if ds(items[-1]["end_s"]) != ds(target):
        errs.append(f"{label}: 最后一项结束于 {fmt_s(items[-1]['end_s'])}，应为 {target:g}")
    return errs


def check_presentation_mode(proposal: dict | None, items: list[dict], voice_key: str, label: str) -> list[str]:
    """只检查明确选择与实际口播是否矛盾；旧方案未选形式时保持兼容。"""
    mode = (proposal or {}).get("presentation_mode")
    spoken = [item.get("id", item.get("shot_id", "")) for item in items if has_voiceover(item, voice_key)]
    if mode == "subtitles_only" and spoken:
        return [f"{label}: 方案选择无口播、仅字幕，但 {', '.join(spoken)} 填写了口播；请清空口播并独立填写 subtitle"]
    if mode == "voiceover" and not spoken:
        return [f"{label}: 方案选择有口播，但全片口播为空；请核对用户选择与稿件"]
    return []


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    a = ap.parse_args(argv)
    p = run_paths(a.run_dir)

    errors: list[str] = []
    warnings: list[str] = []

    manifest = load_json(p["manifest"]) if p["manifest"].exists() else None
    claims = {c["id"]: c for c in (manifest or {}).get("claims", [])}
    profiles = load_profiles()["profiles"]

    proposal = load_json(p["proposal_json"]) if p["proposal_json"].exists() else None
    script = load_json(p["script_json"]) if p["script_json"].exists() else None
    scene = load_json(p["scene_json"]) if p["scene_json"].exists() else None

    if not any([proposal, script, scene]):
        info("[错误] run 目录里没有 proposal.json / script.json / scene_plan.json")
        return 2

    targets = {}
    for name, obj in (("proposal", proposal), ("script", script), ("scene_plan", scene)):
        if obj is not None:
            targets[name] = obj.get("target_duration_s")
    if len({ds(v) for v in targets.values() if v is not None}) > 1:
        errors.append("target_duration_s 不一致：" + ", ".join(f"{k}={v}" for k, v in targets.items()))

    content_type = (proposal or script or scene).get("content_type", "")
    profile = profiles.get(content_type, {})
    typed_objects = {name: obj.get("content_type") for name, obj in (
        ("research_manifest", manifest), ("proposal", proposal), ("script", script), ("scene_plan", scene)
    ) if obj is not None}
    if p["checkpoint"].exists():
        typed_objects["checkpoint"] = load_json(p["checkpoint"]).get("content_type")
    if len(set(typed_objects.values())) > 1:
        errors.append("content_type 不一致：" + ", ".join(f"{name}={kind}" for name, kind in typed_objects.items()))

    # ---- proposal
    if proposal is not None:
        errors.extend(f"proposal: {e}" for e in validate_schema(proposal, "proposal"))
        if not errors:
            outline_total = sum(ds(s["duration_s"]) for s in proposal["recommended"]["outline"])
            if outline_total != ds(proposal["target_duration_s"]):
                errors.append(f"proposal: 大纲时长合计 {outline_total / 10:g}s ≠ 目标 {proposal['target_duration_s']:g}s")
            mix_total = sum(proposal["material_mix"].values())
            if abs(mix_total - 1.0) > 0.011:
                errors.append(f"proposal: material_mix 之和为 {mix_total:.2f}，应为 1")

    # ---- script
    if script is not None:
        s_errs = validate_schema(script, "script")
        errors.extend(f"script: {e}" for e in s_errs)
        if not s_errs:
            errors.extend(check_sequence(script["sections"], script["target_duration_s"], "script", "id"))
            ids = [s["id"] for s in script["sections"]]
            if len(ids) != len(set(ids)):
                errors.append("script: 段落 id 重复")
            for s in script["sections"]:
                refs = s.get("source_refs", [])
                for r in refs:
                    if manifest is not None:
                        _, _, err = resolve_ref(r, claims)
                        if err:
                            errors.append(f"script {s['id']}: source_ref {err}")
                if not refs and not s.get("fact_free"):
                    errors.append(f"script {s['id']}「{s['title']}」: 没有 source_refs，又没有标 fact_free=true。有产品事实就要有依据，没有事实就明确标出来")
                pend = [r for r in refs if claims.get(r.split(".")[0], {}).get("status") == "pending"]
                if pend and not s.get("pending_items"):
                    errors.append(f"script {s['id']}: 引用了待确认结论 {pend}，必须在 pending_items 里说明")
                for r in refs:
                    if claims.get(r.split(".")[0], {}).get("kind") == "style_reference":
                        errors.append(f"script {s['id']}: {r} 是形式参考，不能作为脚本事实依据")
                nar = s.get("narration") or {}
                if nar.get("zh", "").strip() and not nar.get("en", "").strip():
                    errors.append(f"script {s['id']}: 有中文口播但没有英文口播，成片输出是英文")
                sub = s.get("subtitle") or {}
                if sub.get("zh", "").strip() and not sub.get("en", "").strip():
                    errors.append(f"script {s['id']}: 有中文字幕但没有英文字幕，成片输出是英文")
                ost = s.get("on_screen_text") or {}
                if ost.get("zh", "").strip() and not ost.get("en", "").strip():
                    errors.append(f"script {s['id']}: 有中文屏幕文字但没有英文版本")
            if profile.get("safety_note_required") and not (script.get("global_safety_note") or "").strip():
                errors.append(f"script: {content_type} 类型必须填写 global_safety_note（安全提示 / 停止条件）")
            errors.extend(check_presentation_mode(proposal, script["sections"], "narration", "script"))

    # ---- scene_plan
    if scene is not None:
        sc_errs = validate_schema(scene, "scene_plan")
        errors.extend(f"scene_plan: {e}" for e in sc_errs)
        if not sc_errs:
            errors.extend(check_presentation_mode(proposal, scene["shots"], "voiceover", "scene_plan"))
            errors.extend(check_sequence(scene["shots"], scene["target_duration_s"], "scene_plan", "shot_id"))
            ids = [s["shot_id"] for s in scene["shots"]]
            if len(ids) != len(set(ids)):
                errors.append("scene_plan: 镜号重复")
            sections = {s["id"]: s for s in (script or {}).get("sections", [])}
            mode_seconds: dict[str, int] = defaultdict(int)
            step_refs: dict[str, set] = {}
            image_root = (p["root"] / "visual_references").resolve()
            for sh in scene["shots"]:
                mode_seconds[sh["material_mode"]] += ds(sh["end_s"]) - ds(sh["start_s"])
                for ref in sh.get("reference_images", []):
                    path = (p["root"] / Path(ref["path"])).resolve()
                    if not path.is_relative_to(image_root):
                        errors.append(f"镜 {sh['shot_id']}: 参考画面必须位于本 run 的 visual_references/ 下：{ref['path']}")
                    elif not path.is_file():
                        errors.append(f"镜 {sh['shot_id']}: 找不到参考画面文件：{ref['path']}")
                if script is not None:
                    sec = sections.get(sh["section_id"])
                    if not sec:
                        errors.append(f"镜 {sh['shot_id']}: section_id {sh['section_id']} 在 script 中不存在")
                    elif ds(sh["start_s"]) < ds(sec["start_s"]) or ds(sh["end_s"]) > ds(sec["end_s"]):
                        warnings.append(f"镜 {sh['shot_id']}: 时间 {fmt_tc(sh['start_s'])}–{fmt_tc(sh['end_s'])} 超出段落 {sec['id']} 范围 {fmt_tc(sec['start_s'])}–{fmt_tc(sec['end_s'])}")
                if sh["material_mode"] == "screen_recording":
                    if not sh.get("screen_recording"):
                        errors.append(f"镜 {sh['shot_id']}: 录屏镜头必须填写 screen_recording（软件版本、步骤、预期界面结果）")
                elif sh.get("screen_recording"):
                    warnings.append(f"镜 {sh['shot_id']}: material_mode={sh['material_mode']} 却带了 screen_recording 字段")
                if sh["material_mode"] == "reuse" and not sh.get("reuse_asset_id"):
                    warnings.append(f"镜 {sh['shot_id']}: reuse 镜头建议填写 reuse_asset_id")
                if sh["material_mode"] == "shoot":
                    if sh.get("shooting"):
                        for k, label in (("position", "相机位置"), ("frame", "画框"), ("focus", "焦点"), ("movement", "运镜与起落")):
                            if len((sh["shooting"].get(k) or "").strip()) < 6:
                                errors.append(f"镜 {sh['shot_id']}: 拍摄方式的「{label}」太短，要写成摄影能照做的一句话")
                    elif (sh.get("camera") or "").strip():
                        warnings.append(f"镜 {sh['shot_id']}: 只有旧的 camera 标签，没有 shooting 四项（相机位置 / 画框 / 焦点 / 运镜与起落）")
                    else:
                        errors.append(f"镜 {sh['shot_id']}: 实拍镜头必须填写 shooting（相机位置 / 画框 / 焦点 / 运镜与起落）")
                elif sh.get("shooting"):
                    warnings.append(f"镜 {sh['shot_id']}: material_mode={sh['material_mode']} 通常不需要 shooting")
                vo = sh.get("voiceover") or {}
                if vo.get("zh", "").strip() and not vo.get("en", "").strip():
                    errors.append(f"镜 {sh['shot_id']}: 有中文口播但没有英文口播，成片输出是英文")
                ost = sh.get("on_screen_text") or {}
                if ost.get("zh", "").strip() and not ost.get("en", "").strip():
                    errors.append(f"镜 {sh['shot_id']}: 有中文屏幕文字但没有英文版本")
                if (ost.get("en") or ost.get("zh")) and not any(ost.get(k) for k in ("color", "position", "size", "effect")):
                    warnings.append(f"镜 {sh['shot_id']}: 屏幕文字没有任何显示建议（颜色 / 位置 / 大小 / 效果）")
                sub = sh.get("subtitle") or {}
                if sub.get("zh", "").strip() and not sub.get("en", "").strip():
                    errors.append(f"镜 {sh['shot_id']}: 有中文字幕但没有英文字幕")
                if not vo.get("en", "").strip() and not sub.get("en", "").strip() and sh["material_mode"] in ("shoot", "screen_recording"):
                    warnings.append(f"镜 {sh['shot_id']}: 无口播也无字幕，观众只能看画面")
                if (ost.get("zh") or ost.get("en")) and not ost.get("kind"):
                    warnings.append(f"镜 {sh['shot_id']}: 屏幕文字没有标类型（标题卡 / 指引 / 标注 / 要点卡）")
                card_words = ("文字卡", "标题卡", "要点卡", "章节卡", "步骤卡", "回顾卡", "核对卡", "提示卡",
                              "清单卡", "对比卡", "参数卡", "卡片", "步骤标签", "标题")
                if sh["material_mode"] == "composite" and not (ost.get("en") or ost.get("zh")) \
                        and any(w in (sh.get("visual_action", "") + sh.get("material_needs", "")) for w in card_words):
                    errors.append(f"镜 {sh['shot_id']}: 合成的文字卡 / 标题镜头，卡片上的字必须写进 on_screen_text（zh + en）；讲解字幕写入 subtitle")
                refs = sh.get("evidence_refs", [])
                for r in refs:
                    if manifest is None:
                        continue
                    c, st, err = resolve_ref(r, claims)
                    if err:
                        errors.append(f"镜 {sh['shot_id']}: evidence_ref {err}")
                        continue
                    if c.get("steps") and st is None:
                        errors.append(f"镜 {sh['shot_id']}: {r} 是拆了步的流程结论，镜头必须引用到具体步骤（如 {c['steps'][0]['step']}），不能只引用整条")
                    if st is not None:
                        step_refs.setdefault(c["id"], set()).add(st["step"])
                    if c.get("kind") == "style_reference" and sh["material_mode"] != "composite":
                        # 形式参考只能说明「怎么拍」，不能说明「拍的内容对不对」
                        fact_refs = [x for x in refs if claims.get(x.split(".")[0], {}).get("kind") != "style_reference"]
                        if not fact_refs and not (sh.get("evidence_note") or "").strip():
                            errors.append(f"镜 {sh['shot_id']}: 只有形式参考 {r}，没有事实依据也没有 evidence_note")
                if not refs and not (sh.get("evidence_note") or "").strip():
                    errors.append(f"镜 {sh['shot_id']}: evidence_refs 为空且没有 evidence_note")
                pend = [r for r in refs if claims.get(r.split(".")[0], {}).get("status") == "pending"]
                if pend and not sh.get("pending_items"):
                    errors.append(f"镜 {sh['shot_id']}: 引用了待确认结论 {pend}，pending_items 不能为空")

            # ---- 漏步检查：被引用的流程结论，每一步都要有镜头，或在 skipped_steps 里说明原因
            skipped = {s["step"]: s["reason"] for s in scene.get("skipped_steps", [])}
            for sk in skipped:
                c, st, err = resolve_ref(sk, claims)
                if err:
                    errors.append(f"skipped_steps: {err}")
            covered_total = missing_total = 0
            for cid, got in sorted(step_refs.items()):
                all_steps = [st for st in claims[cid].get("steps") or []]
                for st in all_steps:
                    sid = st["step"]
                    if sid in got:
                        covered_total += 1
                    elif sid in skipped:
                        pass
                    elif st.get("optional"):
                        warnings.append(f"漏步检查 {cid}: 可选步骤 {sid}「{st['text']}」没有镜头（资料标为可选，放行）")
                    else:
                        missing_total += 1
                        errors.append(f"漏步检查 {cid}: 步骤 {sid}「{st['text']}」没有任何镜头引用。补镜头，或在 scene_plan.skipped_steps 写明为什么不拍")
            if step_refs:
                info(f"漏步检查：{len(step_refs)} 条流程结论被引用，{covered_total} 步有镜头，{missing_total} 步缺失，{len(skipped)} 步明确跳过")

            total = ds(scene["target_duration_s"])
            info("素材模式时长分布：")
            for m in ("shoot", "screen_recording", "reuse", "composite"):
                sec_ = mode_seconds.get(m, 0)
                planned = (proposal or {}).get("material_mix", {}).get(m)
                planned_s = f"  计划 {planned:.0%}" if planned is not None else ""
                info(f"  {m:<17}{sec_ / 10:>7g}s  {sec_ / total:>5.0%}{planned_s}")
                if planned is not None and abs(sec_ / total - planned) > 0.15:
                    warnings.append(f"scene_plan: {m} 实际占比 {sec_ / total:.0%} 与方案计划 {planned:.0%} 差距超过 15 个百分点，请在方案里更新或说明")

    info("")
    for w in warnings:
        info(f"[提示] {w}")
    if errors:
        for e in errors:
            info(f"[错误] {e}")
        info(f"\n未通过：{len(errors)} 个错误")
        return 1
    info("通过。" + ("" if not warnings else f"（{len(warnings)} 条提示）"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

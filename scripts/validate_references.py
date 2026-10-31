# -*- coding: utf-8 -*-
"""检查获准后的画面缺口是否实际处理；不判断图片美感，不操作浏览器。

用法：python scripts/validate_references.py <run_dir>
旧 checkpoint 未启用本流程时保持兼容；新 run 必须先记录授权决定。
"""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from _common import info, load_json, run_paths, validate_schema


def check(run_dir: str | Path) -> list[str]:
    p = run_paths(run_dir)
    cp = load_json(p["checkpoint"]) if p["checkpoint"].exists() else {}
    if "reference_search" not in cp:
        return []  # 旧 run 不补造授权或历史检索记录。
    errors = validate_schema(cp, "checkpoint")
    if errors:
        return errors
    control = cp["reference_search"]
    consent = control["consent"]
    if consent == "pending":
        return ["视频参考流程尚未确认：先询问是否允许找公开视频并使用用户浏览器取参考帧，记录真实回答。"]
    if not control.get("consent_note", "").strip():
        return ["视频参考授权缺少用户回答及范围记录。"]
    if consent == "declined":
        return []
    if not control.get("started_at"):
        return ["已获准但尚未启动视频参考流程：先运行 checkpoint.py references <run> start。"]
    try:
        started = datetime.fromisoformat(control["started_at"])
        if started.tzinfo is None:
            raise ValueError("missing timezone")
    except ValueError:
        return ["视频参考流程的 started_at 须为带时区的实际启动时间。"]
    if not p["scene_json"].exists():
        return ["尚无分镜草稿，无法按镜号处理参考画面缺口。"]
    scene = load_json(p["scene_json"])
    errors = validate_schema(scene, "scene_plan")
    if errors:
        return errors
    groups = scene.get("reference_search", [])
    if not groups:
        return ["已获准但缺少 reference_search 动作分组与处理结果；仅写待补拍不能结束本流程。"]
    shots = {s["shot_id"]: s for s in scene["shots"]}
    covered: set[str] = set()
    group_ids: set[str] = set()
    for group in groups:
        gid = group["id"]
        if not group["need"].strip() or not group["note"].strip():
            errors.append(f"参考组 {gid}: 需求与结果说明不能只有空白")
        if gid in group_ids:
            errors.append(f"参考组 {gid}: id 重复")
        group_ids.add(gid)
        ids = group["shot_ids"]
        unknown = set(ids) - shots.keys()
        if unknown:
            errors.append(f"参考组 {gid}: 未知镜号 {sorted(unknown)}")
        covered.update(ids)
        status = group["status"]
        attempts = group.get("attempts", [])
        if any(not a["source"].strip() or not a["note"].strip() for a in attempts):
            errors.append(f"参考组 {gid}: 候选来源与处理说明不能只有空白")
        paths = group.get("reference_paths", [])
        refs = [ref for sid in ids if sid in shots for ref in shots[sid].get("reference_images", [])]
        if status == "pending":
            errors.append(f"参考组 {gid}: 仍未处理")
        elif status in ("captured", "reused"):
            if not paths:
                errors.append(f"参考组 {gid}: {status} 必须列出已关联到镜头的图片路径")
            for path in paths:
                matching = [ref for ref in refs if ref["path"] == path]
                if not matching:
                    errors.append(f"参考组 {gid}: 图片 {path} 未关联到本组镜头")
                target = (p["root"] / path).resolve()
                if not target.is_relative_to((p["root"] / "visual_references").resolve()) or not target.is_file():
                    errors.append(f"参考组 {gid}: 图片不在本 run 的 visual_references 内或不存在：{path}")
                if status == "captured" and not any(ref.get("source_timecode", "").strip() for ref in matching):
                    errors.append(f"参考组 {gid}: 视频帧 {path} 缺少时间码")
                if status == "captured" and matching and not any(
                    ref["source"].startswith(a["source"]) for ref in matching for a in attempts if a["outcome"] == "selected"
                ):
                    errors.append(f"参考组 {gid}: 视频帧 {path} 的来源与选中候选不对应")
            if status == "captured" and not any(a["outcome"] == "selected" for a in attempts):
                errors.append(f"参考组 {gid}: 缺少已查看并选中的视频来源记录")
        elif status == "no_match" and not any(a["outcome"] == "rejected" for a in attempts):
            errors.append(f"参考组 {gid}: no_match 需记录实际查看并淘汰的候选，不以本案例未实拍代替搜索")
        elif status == "blocked" and not any(a["outcome"] == "blocked" for a in attempts):
            errors.append(f"参考组 {gid}: blocked 需记录实际工具、登录或预算阻碍")
    missing = shots.keys() - covered
    if missing:
        errors.append(f"尚未检查参考需求的镜号：{', '.join(sorted(missing))}；无需配图的镜头用 not_needed 说明具体原因。")
    return errors


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run_dir")
    args = ap.parse_args(argv)
    p = run_paths(args.run_dir)
    cp = load_json(p["checkpoint"]) if p["checkpoint"].exists() else {}
    errors = check(args.run_dir)
    for error in errors:
        info(f"[错误] {error}")
    if errors:
        return 1
    if not cp.get("reference_search"):
        info("旧 run 未启用授权与检索记录检查；不推断其已完成抽帧。")
    elif cp["reference_search"]["consent"] == "declined":
        info("用户未启用在线视频搜帧；保留已有参考及明确缺口。")
    else:
        info("视频参考记录检查通过；来源选择、画面匹配与清晰度仍由 AI 看图审阅。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""一键检查一个 run：资料 → 时长与引用 → 风格与文字负担 → 导出 md/csv → 签收单。

用法：python check_run.py <run_dir> [--no-export]
任一文件校验失败返回非零。返回零不代表内容审阅或执行条件已通过；另列开放缺口。
"""
from __future__ import annotations

import argparse
import sys

import checkpoint
import export_scene_plan
import export_script
import validate_research
import validate_references
import validate_timing
import validate_writing
from _common import group_pending, load_json, run_paths, info


def report_execution_gaps(paths: dict) -> None:
    """仅报告记录中的未决事项，不自动签收或判定工艺可执行。"""
    manifest = load_json(paths["manifest"]) if paths["manifest"].exists() else {}
    open_gaps = [g for g in manifest.get("gaps", []) if g.get("status", "open") == "open"]
    blockers = [g for g in open_gaps if any(b != "none" for b in g.get("blocks", []))]
    key = "scene_json" if paths["scene_json"].exists() else "script_json"
    artifact = load_json(paths[key]) if paths[key].exists() else {}
    items_key, id_key, label = ("shots", "shot_id", "分镜") if key == "scene_json" else ("sections", "id", "脚本")
    pending = group_pending(artifact.get(items_key, []), id_key)
    info(f"资料缺口：{len(open_gaps)} 项开放，其中 {len(blockers)} 项标记为阻碍后续阶段；{label}待确认：{len(pending)} 项（按原文归并，两类记录可能重合）。")
    if blockers or pending:
        info("执行准备：仍有未解决事项，当前按待确认稿审阅；文件校验不会解除所列阻碍，执行前须核实。")
    else:
        info("执行准备：未记录阻碍项；实际内容与现场条件仍需核对，文件校验不代替审阅或签收。")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run_dir")
    ap.add_argument("--no-export", action="store_true")
    a = ap.parse_args(argv)
    p = run_paths(a.run_dir)
    failed = []

    def section(title: str) -> None:
        info("")
        info("=" * 8 + f" {title} " + "=" * 8)

    has_downstream = any(p[k].exists() for k in ("proposal_json", "script_json", "scene_json"))
    if p["manifest"].exists():
        section("validate_research")
        if validate_research.main([a.run_dir]) != 0:
            failed.append("validate_research")
    elif has_downstream:
        info("[错误] 有 proposal / script / scene_plan 却没有 research_manifest.json：事实无从追溯")
        failed.append("research_manifest 缺失")
    else:
        info("（无 research_manifest.json，跳过 research 校验）")

    if has_downstream:
        section("validate_timing")
        if validate_timing.main([a.run_dir]) != 0:
            failed.append("validate_timing")
        section("validate_writing")
        if validate_writing.main([a.run_dir]) != 0:
            failed.append("validate_writing")
        if p["scene_json"].exists() and not failed:
            section("validate_references")
            if validate_references.main([a.run_dir]) != 0:
                failed.append("validate_references")

    if not a.no_export and not failed:
        if p["script_json"].exists():
            section("export_script")
            if export_script.main([a.run_dir]) != 0:
                failed.append("export_script")
        if p["scene_json"].exists() and not failed:
            section("export_scene_plan")
            if export_scene_plan.main([a.run_dir]) != 0:
                failed.append("export_scene_plan")
    elif not a.no_export:
        info("（校验未通过，跳过导出；已有导出文件未更新）")

    if p["checkpoint"].exists():
        section("checkpoint")
        checkpoint.main(["status", a.run_dir])

    info("")
    if failed:
        info(f"未通过：{', '.join(failed)}")
        return 1
    info("文件结构与引用检查通过；文字密度提示及内容判断仍按审阅规则处理。")
    report_execution_gaps(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())

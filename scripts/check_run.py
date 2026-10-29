# -*- coding: utf-8 -*-
"""一键检查一个 run：资料 → 时长与引用 → 风格与文字负担 → 导出 md/csv → 签收单。

用法：python check_run.py <run_dir> [--no-export]
任一校验失败返回非零。用于验收示例，也用于每个关卡前的自查。
"""
from __future__ import annotations

import argparse
import sys

import checkpoint
import export_scene_plan
import export_script
import validate_research
import validate_timing
import validate_writing
from _common import run_paths, info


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
    info("全部通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# -*- coding: utf-8 -*-
"""校验 research_manifest.json：结构、来源权威性、覆盖度。

用法：python validate_research.py <run_dir> [--no-write]

检查项：
  1. 符合 schema。
  2. 每条 claim 的 doc_id 存在，authority 与文档一致。
  3. kind 为 fact / procedure / safety 的 claim，authority 必须是 canonical 或 official。
     inspiration_only 的文档只能支撑 kind=style_reference 且 usable_for=[style_reference] 的 claim。
  4. status=pending 必须写 pending_reason。
  5. 按 content_profiles 的 required_confirmations 与已启用的 optional_confirmations 计算覆盖度：
     covered（有 confirmed claim）/ pending（只有 pending claim）/ missing（没有）。
     missing 的 key 必须出现在 gaps 里，否则报错。结果写回 manifest.coverage。
  6. 列出当前阻碍 proposal / script / scene_plan 的 open gaps。
"""
from __future__ import annotations

import argparse
import sys

from _common import (
    FACT_AUTHORITIES,
    dump_json,
    load_json,
    load_profiles,
    run_paths,
    validate_schema,
    info,
)


def check(manifest: dict, profile: dict) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []

    errors.extend(validate_schema(manifest, "research_manifest"))
    if errors:
        return errors, warnings, {}

    docs = {d["doc_id"]: d for d in manifest["documents"]}
    if len(docs) != len(manifest["documents"]):
        errors.append("documents 里有重复的 doc_id")
    required = profile.get("required_confirmations", [])
    optional = profile.get("optional_confirmations", [])
    valid_keys = {rc["key"] for rc in required + optional}

    claim_ids = set()
    for c in manifest["claims"]:
        cid = c["id"]
        if cid in claim_ids:
            errors.append(f"{cid}: claim id 重复")
        claim_ids.add(cid)
        d = docs.get(c["doc_id"])
        if not d:
            errors.append(f"{cid}: doc_id {c['doc_id']} 不存在于 documents")
            continue
        if c["authority"] != d["authority"]:
            errors.append(f"{cid}: authority={c['authority']} 与文档 {d['doc_id']} 的 {d['authority']} 不一致")
        if c["kind"] in ("fact", "procedure", "safety"):
            if c["authority"] not in FACT_AUTHORITIES:
                errors.append(f"{cid}: {c['kind']} 类结论只能来自内部知识库或官方来源，当前 authority={c['authority']}")
            if "style_reference" in c["usable_for"]:
                warnings.append(f"{cid}: 事实性 claim 的 usable_for 含 style_reference，通常不需要")
        else:  # style_reference
            if c["usable_for"] != ["style_reference"]:
                errors.append(f"{cid}: kind=style_reference 的 usable_for 只能是 [\"style_reference\"]，当前 {c['usable_for']}")
        if d["authority"] == "inspiration_only" and c["kind"] != "style_reference":
            errors.append(f"{cid}: 外部灵感来源 {d['doc_id']} 不能支撑 {c['kind']} 类结论")
        if c["status"] == "pending" and not c.get("pending_reason", "").strip():
            errors.append(f"{cid}: status=pending 必须填写 pending_reason")
        if len(c["evidence_excerpt"].strip()) < 6 and d["authority"] != "inspiration_only":
            warnings.append(f"{cid}: evidence_excerpt 过短，难以核对")
        if d["authority"] != "inspiration_only" and not d.get("snapshot_path"):
            warnings.append(f"{cid}: 文档 {d['doc_id']} 没有快照，摘录无法核对（手工登记的内部 / 官方文档请补 snapshot_path）")
        bad_keys = [k for k in (c.get("covers") or []) if k not in valid_keys]
        if bad_keys:
            errors.append(f"{cid}: covers 里的 {bad_keys} 不是本类型的确认项 key，可用：{sorted(valid_keys)}")
        steps = c.get("steps") or []
        if steps:
            seen_steps = set()
            for i, st in enumerate(steps, 1):
                sid = st["step"]
                if not sid.startswith(cid + "."):
                    errors.append(f"{cid}: 步骤编号 {sid} 不属于本结论，应为 {cid}.<序号>")
                if sid in seen_steps:
                    errors.append(f"{cid}: 步骤编号 {sid} 重复")
                seen_steps.add(sid)
                if not (st.get("excerpt") or "").strip():
                    warnings.append(f"{sid}: 步骤没有原文摘录，无法核对")
        elif c["kind"] == "procedure" and len(c["claim"]) > 60:
            warnings.append(f"{cid}: 流程类结论较长却没有拆步（steps），分镜将无法逐步核对是否漏动作")

    # 覆盖度
    coverage: dict[str, str] = {}
    gap_topics = {g["topic"] for g in manifest["gaps"]}
    used_keys = gap_topics | {key for c in manifest["claims"] for key in (c.get("covers") or [])}
    active = required + [rc for rc in optional if rc["key"] in used_keys]
    for rc in active:
        key = rc["key"]
        related = [c for c in manifest["claims"] if key in (c.get("covers") or [])]
        if any(c["status"] == "confirmed" for c in related):
            coverage[key] = "covered"
        elif related:
            coverage[key] = "pending"
        else:
            coverage[key] = "missing"
            if key not in gap_topics:
                errors.append(f"必确认项「{rc['label']}」({key}) 没有任何 claim，也没有登记到 gaps。缺资料要写成待确认，不能跳过")
    return errors, warnings, coverage


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--no-write", action="store_true", help="不把 coverage 写回 manifest")
    a = ap.parse_args(argv)

    paths = run_paths(a.run_dir)
    if not paths["manifest"].exists():
        info(f"[错误] 找不到 {paths['manifest']}")
        return 2
    manifest = load_json(paths["manifest"])
    profiles = load_profiles()["profiles"]
    profile = profiles.get(manifest.get("content_type", ""), {})

    errors, warnings, coverage = check(manifest, profile)

    info(f"research_manifest: {len(manifest.get('documents', []))} 篇文档，{len(manifest.get('claims', []))} 条结论，{len(manifest.get('gaps', []))} 个缺口")
    if coverage:
        info("")
        info("必确认项覆盖度：")
        labels = {rc["key"]: rc["label"] for rc in profile.get("required_confirmations", []) + profile.get("optional_confirmations", [])}
        for k, v in coverage.items():
            mark = {"covered": "✓", "pending": "△", "missing": "✗"}[v]
            info(f"  {mark} {labels.get(k, k)} [{k}] → {v}")
        if not a.no_write and not errors:
            manifest["coverage"] = coverage
            dump_json(paths["manifest"], manifest)

    open_gaps = [g for g in manifest.get("gaps", []) if g.get("status", "open") == "open"]
    if open_gaps:
        info("")
        info("覆盖度仅表示已有对应结论，不表示同主题的开放缺口已解决。")
        info("未解决的缺口：")
        for g in open_gaps:
            blocks = ", ".join(g.get("blocks", [])) or "none"
            info(f"  - [{g['topic']}] {g['question']}  （阻碍：{blocks}）")

    if warnings:
        info("")
        for w in warnings:
            info(f"[提示] {w}")
    if errors:
        info("")
        for e in errors:
            info(f"[错误] {e}")
        info(f"\n未通过：{len(errors)} 个错误")
        return 1
    info("\n资料结构与来源引用检查通过；开放缺口仍按所列范围处理。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

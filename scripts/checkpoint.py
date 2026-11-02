# -*- coding: utf-8 -*-
"""阶段签收单。每个 run 目录一个 checkpoint.json，记录四个阶段走到哪、谁点了头。

用法：
  python checkpoint.py init   <run_dir> --content-type software_tutorial --topic "..." [--policy per_gate|all_at_once]
  python checkpoint.py set    <run_dir> <stage> <status> [--notes "..."]
  python checkpoint.py approve <run_dir> <stage> [--notes "..."]
  python checkpoint.py revise <run_dir> <stage> --notes "用户要改什么"
  python checkpoint.py policy <run_dir> all_at_once|per_gate
   python checkpoint.py references <run_dir> grant|decline|start [--notes "用户回答及范围"]
  python checkpoint.py status <run_dir>
  python checkpoint.py next   <run_dir>

规则：
  - gates 里的阶段（默认 proposal / script / scene_plan）在 per_gate 策略下，
    `set <stage> completed` 会被改写成 awaiting_human，并提示结束本轮等用户回复。
  - approve 把该阶段置为 completed + human_approved=true。
  - revise 把该阶段置为 revising，version 加一，清掉 human_approved。
  - all_at_once 策略下关卡不阻断，但 status 里仍会标出哪些阶段没有人工确认。
  - 上游未 completed 时不能推进或确认下游；未完成的阶段不能直接 approve。
  - 切换策略会重新计算未确认的产物关卡状态，不伪造 human_approved。
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from _common import (
    STAGES,
    CONTENT_TYPES,
    dump_json,
    load_json,
    load_profiles,
    load_writing_profiles,
    now_iso,
    run_paths,
    validate_schema,
    die,
    info,
)


def _gates() -> list[str]:
    return list(load_profiles().get("gates", ["proposal", "script", "scene_plan"]))


def _load(run_dir: str) -> dict:
    p = run_paths(run_dir)["checkpoint"]
    if not p.exists():
        die(f"没有 checkpoint.json：{p}。先运行 checkpoint.py init")
    return load_json(p)


def _save(run_dir: str, cp: dict) -> None:
    errs = validate_schema(cp, "checkpoint")
    if errs:
        die("checkpoint 不合法：\n  " + "\n  ".join(errs))
    dump_json(run_paths(run_dir)["checkpoint"], cp)


def _require_upstream_completed(cp: dict, stage: str) -> None:
    for previous in STAGES[:STAGES.index(stage)]:
        status = cp["stages"].get(previous, {}).get("status", "not_started")
        if status != "completed":
            die(f"不能推进 {stage}：上游 {previous} 仍为 {status}。先完成该阶段及其确认。")


def _require_reference_review(run_dir: str) -> None:
    from validate_references import check
    errors = check(run_dir)
    if errors:
        die("不能提交分镜，视频参考流程尚未完成：\n  " + "\n  ".join(errors))


def _require_writing_plan(run_dir: str, cp: dict) -> None:
    if not cp.get("writing_sample_required"):
        return
    from validate_writing import check_writing_plan
    path = run_paths(run_dir)["proposal_json"]
    if not path.exists():
        die("不能提交方案：先写清表达形式、主风格及一小段代表性文案。")
    proposal = load_json(path)
    errors = validate_schema(proposal, "proposal")
    if not errors:
        errors = check_writing_plan(proposal, load_writing_profiles(), required=True)
    if errors:
        die("不能提交方案，文案设置尚未齐备：\n  " + "\n  ".join(errors))


def cmd_init(a) -> int:
    p = run_paths(a.run_dir)
    if p["checkpoint"].exists() and not a.force:
        die(f"已存在 {p['checkpoint']}，加 --force 才会覆盖")
    if a.content_type not in CONTENT_TYPES:
        die(f"content_type 必须是 {CONTENT_TYPES} 之一")
    gates = _gates()
    cp = {
        "run_id": Path(a.run_dir).name,
        "content_type": a.content_type,
        "topic": a.topic or "",
        "created_at": now_iso(),
        "approval_policy": a.policy,
        "writing_sample_required": True,
        "reference_search": {"consent": "pending"},
        "stages": {
            s: {"status": "not_started", "gated": s in gates, "human_approved": False, "version": 1}
            for s in STAGES
        },
    }
    p["root"].mkdir(parents=True, exist_ok=True)
    (p["snapshots"]).mkdir(parents=True, exist_ok=True)
    _save(a.run_dir, cp)
    info(f"已创建 {p['checkpoint']}（策略：{a.policy}，关卡：{', '.join(gates)}）")
    return 0


def cmd_set(a) -> int:
    cp = _load(a.run_dir)
    if a.status in ("in_progress", "awaiting_human", "completed"):
        _require_upstream_completed(cp, a.stage)
    if a.stage == "scene_plan" and a.status in ("awaiting_human", "completed"):
        _require_reference_review(a.run_dir)
    if a.stage == "proposal" and a.status in ("awaiting_human", "completed"):
        _require_writing_plan(a.run_dir, cp)
    st = cp["stages"].setdefault(a.stage, {"status": "not_started"})
    status = a.status
    gated = st.get("gated", False) and cp["approval_policy"] == "per_gate"
    if status == "completed" and gated and not st.get("human_approved"):
        status = "awaiting_human"
    st["status"] = status
    st["updated_at"] = now_iso()
    if a.notes:
        st["notes"] = a.notes
    _save(a.run_dir, cp)
    info(f"{a.stage} -> {status}")
    if status == "awaiting_human":
        info("【关卡】该阶段等待用户确认。把产物摘要和待确认项给用户看，然后结束本轮；"
             "下一步只能由用户的回复触发。用户同意后运行 checkpoint.py approve。")
    return 0


def cmd_approve(a) -> int:
    cp = _load(a.run_dir)
    _require_upstream_completed(cp, a.stage)
    st = cp["stages"].setdefault(a.stage, {"status": "not_started"})
    if st["status"] not in ("awaiting_human", "completed"):
        die(f"不能确认 {a.stage}：当前为 {st['status']}。先完成产物并 set ... completed。")
    if a.stage == "scene_plan":
        _require_reference_review(a.run_dir)
    if a.stage == "proposal":
        _require_writing_plan(a.run_dir, cp)
    st["status"] = "completed"
    st["human_approved"] = True
    st["updated_at"] = now_iso()
    if a.notes:
        st["notes"] = a.notes
    _save(a.run_dir, cp)
    info(f"{a.stage} 已由用户确认（v{st.get('version', 1)}）")
    return 0


def cmd_revise(a) -> int:
    cp = _load(a.run_dir)
    st = cp["stages"].setdefault(a.stage, {"status": "not_started"})
    st["status"] = "revising"
    st["human_approved"] = False
    st["version"] = int(st.get("version", 1)) + 1
    st["updated_at"] = now_iso()
    st["notes"] = a.notes
    # 下游阶段一并退回：上游变了，下游的确认作废
    passed = False
    for s in STAGES:
        if s == a.stage:
            passed = True
            continue
        if passed and cp["stages"].get(s, {}).get("status") not in (None, "not_started"):
            cp["stages"][s]["status"] = "not_started"
            cp["stages"][s]["human_approved"] = False
            cp["stages"][s]["notes"] = f"因 {a.stage} 返工而作废，需重做"
    _save(a.run_dir, cp)
    info(f"{a.stage} 进入返工 v{st['version']}：{a.notes}")
    return 0


def cmd_references(a) -> int:
    cp = _load(a.run_dir)
    control = cp.setdefault("reference_search", {"consent": "pending"})
    if a.action in ("grant", "decline"):
        if not a.notes.strip():
            die("须在 --notes 记录用户的实际回答与授权范围，不自行推定许可。")
        control["consent"] = "granted" if a.action == "grant" else "declined"
        control["consent_note"] = a.notes
    else:
        if control["consent"] != "granted":
            die("用户尚未允许在线视频检索与浏览器取参考帧，不能启动。")
        if not run_paths(a.run_dir)["scene_json"].exists():
            die("先写分镜草稿、明确动作缺口，再启动参考检索。")
        control.setdefault("started_at", now_iso())
    _save(a.run_dir, cp)
    info(f"视频参考授权：{control['consent']}；无需逐视频重复询问同范围许可。")
    if a.action == "start":
        info("参考检索已启动：默认整轮 10 分钟预算，每组最多 2 条候选、每条最多 3 次定位调整；达到预算先交付已有结果与具体缺口。")
    return 0


def cmd_policy(a) -> int:
    cp = _load(a.run_dir)
    proposal = cp["stages"].get("proposal", {})
    if a.policy == "all_at_once" and proposal.get("status") == "awaiting_human" and not proposal.get("human_approved"):
        _require_writing_plan(a.run_dir, cp)
    scene = cp["stages"].get("scene_plan", {})
    if a.policy == "all_at_once" and scene.get("status") == "awaiting_human" and not scene.get("human_approved"):
        _require_reference_review(a.run_dir)
    cp["approval_policy"] = a.policy
    for st in cp["stages"].values():
        if not st.get("gated") or st.get("human_approved"):
            continue
        if a.policy == "all_at_once" and st["status"] == "awaiting_human":
            st["status"] = "completed"
            st["updated_at"] = now_iso()
        elif a.policy == "per_gate" and st["status"] == "completed":
            st["status"] = "awaiting_human"
            st["updated_at"] = now_iso()
    _save(a.run_dir, cp)
    info(f"确认策略 -> {a.policy}")
    return 0


def _next_stage(cp: dict) -> tuple[str | None, str]:
    for s in STAGES:
        st = cp["stages"].get(s, {"status": "not_started"})
        if st["status"] == "awaiting_human":
            return s, f"阻塞：{s} 等待用户确认"
        if st["status"] in ("not_started", "in_progress", "revising"):
            return s, f"下一步：{s}（{st['status']}）"
    return None, "四个阶段都已完成"


def cmd_status(a) -> int:
    cp = _load(a.run_dir)
    info(f"run: {cp['run_id']}  类型: {cp['content_type']}  策略: {cp['approval_policy']}")
    if cp.get("topic"):
        info(f"主题: {cp['topic']}")
    control = cp.get("reference_search")
    if control:
        info(f"视频参考授权：{control['consent']}，与 Atomm 实测许可分别记录。")
        scene_path = run_paths(a.run_dir)["scene_json"]
        try:
            scene = load_json(scene_path) if scene_path.exists() else {}
            groups = scene.get("reference_search", []) if isinstance(scene, dict) else []
        except (OSError, ValueError):
            groups = []
        submitted = cp["stages"].get("scene_plan", {}).get("status") in ("awaiting_human", "completed")
        if submitted and isinstance(groups, list) and groups and all(isinstance(g, dict) and g.get("status") in ("reused", "captured", "no_match", "blocked", "not_needed") for g in groups):
            info("参考组已有处理结果记录；仍需核对图片质量与具体缺口。")
        elif control.get("started_at"):
            try:
                elapsed = (datetime.fromisoformat(now_iso()) - datetime.fromisoformat(control["started_at"])).total_seconds() / 60
                info(f"参考流程自启动约 {max(0, elapsed):.1f} 分钟；10 分钟为整轮执行预算，超时停止新增检索并整理已有结果。")
            except (ValueError, TypeError):
                info("参考流程启动时间格式无效，请核对记录。")
    info("")
    info(f"{'阶段':<12}{'状态':<16}{'关卡':<6}{'已确认':<8}{'版本':<6}备注")
    for s in STAGES:
        st = cp["stages"].get(s, {"status": "not_started"})
        approved = ("是" if st.get("human_approved") else "否") if st.get("gated") else "—"
        info(f"{s:<12}{st['status']:<16}{('是' if st.get('gated') else '否'):<6}"
             f"{approved:<8}v{st.get('version', 1):<5}{st.get('notes', '')}")
    info("")
    _, msg = _next_stage(cp)
    info(msg)
    return 0


def cmd_next(a) -> int:
    cp = _load(a.run_dir)
    s, msg = _next_stage(cp)
    info(msg)
    return 1 if (s and cp["stages"][s]["status"] == "awaiting_human") else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init"); p.add_argument("run_dir")
    p.add_argument("--content-type", required=True); p.add_argument("--topic", default="")
    p.add_argument("--policy", default="per_gate", choices=["per_gate", "all_at_once"])
    p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_init)

    p = sub.add_parser("set"); p.add_argument("run_dir"); p.add_argument("stage", choices=STAGES)
    p.add_argument("status", choices=["not_started", "in_progress", "awaiting_human", "completed", "revising"])
    p.add_argument("--notes", default=""); p.set_defaults(fn=cmd_set)

    p = sub.add_parser("approve"); p.add_argument("run_dir"); p.add_argument("stage", choices=STAGES)
    p.add_argument("--notes", default=""); p.set_defaults(fn=cmd_approve)

    p = sub.add_parser("revise"); p.add_argument("run_dir"); p.add_argument("stage", choices=STAGES)
    p.add_argument("--notes", required=True); p.set_defaults(fn=cmd_revise)

    p = sub.add_parser("policy"); p.add_argument("run_dir")
    p.add_argument("policy", choices=["per_gate", "all_at_once"]); p.set_defaults(fn=cmd_policy)

    p = sub.add_parser("references", help="记录视频搜帧许可或启动已获准流程"); p.add_argument("run_dir")
    p.add_argument("action", choices=["grant", "decline", "start"])
    p.add_argument("--notes", default=""); p.set_defaults(fn=cmd_references)

    p = sub.add_parser("status"); p.add_argument("run_dir"); p.set_defaults(fn=cmd_status)
    p = sub.add_parser("next"); p.add_argument("run_dir"); p.set_defaults(fn=cmd_next)

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())

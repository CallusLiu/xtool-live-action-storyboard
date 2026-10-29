# -*- coding: utf-8 -*-
"""公共工具：UTF-8 强制、JSON/YAML 读写、极简 JSON Schema 校验、时长换算。

所有脚本都从这里导入。Windows 上默认编码是 GBK，这里在导入时把 stdout/stderr
切到 UTF-8，文件读写一律显式 encoding="utf-8"。
"""
from __future__ import annotations

import io
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

# ---- 编码 -------------------------------------------------------------------
for _stream_name in ("stdout", "stderr"):
    _stream = getattr(sys, _stream_name)
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # pragma: no cover
            pass

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = SKILL_ROOT / "schemas"
CONFIG_DIR = SKILL_ROOT / "config"

STAGES = ["research", "proposal", "script", "scene_plan"]
CONTENT_TYPES = [
    "machine_training",
    "case_tutorial",
    "product_unboxing",
    "service_troubleshooting",
    "software_tutorial",
    "product_promo",
]
FACT_AUTHORITIES = ("canonical", "official")


# ---- 文件读写 ---------------------------------------------------------------
def read_text(path: Path | str) -> str:
    return Path(path).read_text(encoding="utf-8")


def write_text(path: Path | str, text: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def load_json(path: Path | str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dump_json(path: Path | str, data: Any) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def load_yaml(path: Path | str) -> Any:
    try:
        import yaml  # type: ignore
    except ImportError:
        die("缺少 PyYAML，请先 pip install pyyaml")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_profiles() -> dict:
    return load_yaml(CONFIG_DIR / "content_profiles.yaml")


def load_writing_profiles() -> dict:
    return load_yaml(CONFIG_DIR / "writing_profiles.yaml")


def resolve_writing_style(content_type: str, *objects: dict) -> dict:
    """方案设置优先，已有产物无设置时使用内容类型默认值。"""
    config = load_writing_profiles()
    for obj in objects:
        if obj.get("writing_style"):
            return dict(obj["writing_style"])
    return {"preset": config["default_by_content_type"].get(content_type, config["default_style"])}


def writing_style_summary(content_type: str, *objects: dict) -> str:
    style = resolve_writing_style(content_type, *objects)
    preset = style["preset"]
    label = load_writing_profiles()["styles"].get(preset, {}).get("label", preset)
    return label + (f"；补充要求：{style['notes']}" if style.get("notes") else "")


def load_registry(explicit: str | None = None) -> dict:
    """优先读真实的 source_registry.yaml，没有就退回 example 并提示。"""
    if explicit:
        return load_yaml(explicit)
    real = CONFIG_DIR / "source_registry.yaml"
    if real.exists():
        return load_yaml(real)
    warn("未找到 config/source_registry.yaml，使用 source_registry.example.yaml（路径与节点都是占位值）")
    return load_yaml(CONFIG_DIR / "source_registry.example.yaml")


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


# ---- 输出 -------------------------------------------------------------------
def info(msg: str) -> None:
    print(msg)


def warn(msg: str) -> None:
    print(f"[警告] {msg}", file=sys.stderr)


def die(msg: str, code: int = 2) -> None:
    print(f"[错误] {msg}", file=sys.stderr)
    sys.exit(code)


# ---- 口播与字幕 -------------------------------------------------------------
def has_voiceover(item: dict, voice_key: str = "voiceover") -> bool:
    return any((item.get(voice_key) or {}).get(lang, "").strip() for lang in ("zh", "en"))


def subtitle_text(item: dict, voice_key: str = "voiceover") -> dict[str, str]:
    """明确填写的字幕优先；省略或双语均为空时，默认沿用口播。不修改原始 JSON。"""
    sub = item.get("subtitle") or {}
    source = sub if any(sub.get(lang, "").strip() for lang in ("zh", "en")) else item.get(voice_key) or {}
    return {lang: source.get(lang, "") for lang in ("zh", "en")}


def group_pending(items: list[dict], id_key: str) -> list[dict]:
    """归并相同的待确认原文并保留适用范围；不推断相近措辞或删除原始记录。"""
    groups: dict[str, dict] = {}
    for item in sorted(items, key=lambda x: ds(x["start_s"])):
        for text in item.get("pending_items", []):
            text = text.strip()
            if not text:
                continue
            if text not in groups:
                groups[text] = {"id": f"P{len(groups) + 1:02}", "text": text, "item_ids": []}
            if item[id_key] not in groups[text]["item_ids"]:
                groups[text]["item_ids"].append(item[id_key])
    return list(groups.values())


# ---- 时长：统一换成十分之一秒的整数再比较 -----------------------------------
def ds(seconds: float | int) -> int:
    """秒 -> 十分之一秒整数。0.1 秒以下的差异视为相等。"""
    return int(round(float(seconds) * 10))


def fmt_s(seconds: float | int) -> str:
    v = ds(seconds) / 10
    return f"{v:.1f}".rstrip("0").rstrip(".") if v != int(v) else str(int(v))


def fmt_tc(seconds: float | int) -> str:
    """秒 -> mm:ss.d"""
    total = ds(seconds)
    m, rest = divmod(total, 600)
    s, d = divmod(rest, 10)
    return f"{m:02d}:{s:02d}.{d}"


# ---- 极简 JSON Schema 校验 --------------------------------------------------
# 有 jsonschema 就用 jsonschema；没有就用下面这个只支持本项目用到的关键字的实现。

def _mini_validate(schema: dict, data: Any, path: str = "$") -> list[str]:
    errors: list[str] = []

    if "const" in schema and data != schema["const"]:
        errors.append(f"{path}: 必须等于 {schema['const']!r}，实际 {data!r}")
        return errors

    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path}: 取值 {data!r} 不在允许范围 {schema['enum']}")
        return errors

    t = schema.get("type")
    if t:
        ok = {
            "object": isinstance(data, dict),
            "array": isinstance(data, list),
            "string": isinstance(data, str),
            "number": isinstance(data, (int, float)) and not isinstance(data, bool),
            "integer": isinstance(data, int) and not isinstance(data, bool),
            "boolean": isinstance(data, bool),
            "null": data is None,
        }.get(t, True)
        if not ok:
            errors.append(f"{path}: 类型应为 {t}，实际 {type(data).__name__}")
            return errors

    if isinstance(data, str):
        if "minLength" in schema and len(data) < schema["minLength"]:
            errors.append(f"{path}: 不能为空")
        if "pattern" in schema and not re.search(schema["pattern"], data):
            errors.append(f"{path}: {data!r} 不符合格式 {schema['pattern']}")

    if isinstance(data, (int, float)) and not isinstance(data, bool):
        if "minimum" in schema and data < schema["minimum"]:
            errors.append(f"{path}: {data} 小于最小值 {schema['minimum']}")
        if "maximum" in schema and data > schema["maximum"]:
            errors.append(f"{path}: {data} 大于最大值 {schema['maximum']}")

    if isinstance(data, list):
        if "minItems" in schema and len(data) < schema["minItems"]:
            errors.append(f"{path}: 至少需要 {schema['minItems']} 项")
        if "maxItems" in schema and len(data) > schema["maxItems"]:
            errors.append(f"{path}: 最多允许 {schema['maxItems']} 项")
        if "items" in schema:
            for i, item in enumerate(data):
                errors.extend(_mini_validate(schema["items"], item, f"{path}[{i}]"))

    if isinstance(data, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in data:
                errors.append(f"{path}: 缺少必填字段 {key!r}")
        for key, val in data.items():
            if key in props:
                errors.extend(_mini_validate(props[key], val, f"{path}.{key}"))
            elif "additionalProperties" in schema:
                ap = schema["additionalProperties"]
                if ap is False:
                    errors.append(f"{path}: 不允许的字段 {key!r}")
                elif isinstance(ap, dict):
                    errors.extend(_mini_validate(ap, val, f"{path}.{key}"))
    return errors


def validate_schema(data: Any, schema_name: str) -> list[str]:
    """返回错误列表，空列表即通过。schema_name 如 'scene_plan'。"""
    schema = load_json(SCHEMA_DIR / f"{schema_name}.schema.json")
    try:
        import jsonschema  # type: ignore

        validator = jsonschema.Draft7Validator(schema)
        out = []
        for e in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
            loc = "$" + "".join(
                f"[{p}]" if isinstance(p, int) else f".{p}" for p in e.absolute_path
            )
            out.append(f"{loc}: {e.message}")
        return out
    except ImportError:
        return _mini_validate(schema, data)


# ---- run 目录 ---------------------------------------------------------------
def run_paths(run_dir: Path | str) -> dict[str, Path]:
    r = Path(run_dir)
    return {
        "root": r,
        "checkpoint": r / "checkpoint.json",
        "manifest": r / "research_manifest.json",
        "packet": r / "research_packet.md",
        "proposal_json": r / "proposal.json",
        "proposal_md": r / "proposal.md",
        "script_json": r / "script.json",
        "script_md": r / "script.md",
        "scene_json": r / "scene_plan.json",
        "scene_md": r / "scene_plan.md",
        "scene_csv": r / "scene_plan.csv",
        "writing_review": r / "writing_review.md",
        "sources": r / "sources",
        "snapshots": r / "sources" / "snapshots",
        "index": r / "sources" / "index.json",
    }


def slugify(text: str) -> str:
    text = re.sub(r"[\\/:*?\"<>|\s]+", "-", text.strip())
    return text.strip("-") or "run"

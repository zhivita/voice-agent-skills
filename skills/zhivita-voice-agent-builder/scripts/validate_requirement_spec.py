#!/usr/bin/env python3
"""
agent_requirement_spec.json v1.0 确定性本地校验脚本（6 类 Schema 规则 + 3 项数组唯一性）。

用法：
  python3 validate_requirement_spec.py /absolute/path/to/agent_requirement_spec.json
退出码：
  0 = 校验通过
  2 = 校验失败或参数错误
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ALLOWED_PERSONA_TONES = {"亲切顾问", "干练客服", "专业专家", "热情销售"}
ALLOWED_PROACTIVE_LEVELS = {"积极推进", "适度引导", "解答为主"}


def validate_spec(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["[$] 根节点必须是 JSON 对象"]

    top_allowed = {"schemaVersion", "basicInfo", "businessRequirements", "callbackRequirements"}
    for extra in sorted(set(data.keys()) - top_allowed):
        errors.append(f"[{extra}] 非法额外字段（additionalProperties: false；附件不得写入本结构体）")
    for req in sorted(top_allowed - set(data.keys())):
        errors.append(f"[{req}] 缺少必填顶层字段")

    if data.get("schemaVersion") != "1.0":
        errors.append('[schemaVersion] 必须固定为字符串 "1.0"')

    bi = data.get("basicInfo")
    if isinstance(bi, dict):
        for extra in sorted(set(bi.keys()) - {"industry", "sceneType", "background", "goal"}):
            errors.append(f"[basicInfo.{extra}] 非法额外字段")
        for f in ("industry", "sceneType", "background", "goal"):
            v = bi.get(f)
            if not isinstance(v, str) or not v.strip():
                errors.append(f"[basicInfo.{f}] 必须为非空字符串")
        if isinstance(bi.get("industry"), str) and bi["industry"].strip() == "其他":
            errors.append('[basicInfo.industry] 严禁填字面量 "其他"，请填具体中文行业名')
        if isinstance(bi.get("sceneType"), str) and bi["sceneType"].strip() == "其他":
            errors.append('[basicInfo.sceneType] 严禁填字面量 "其他"，请填具体中文场景名')
        if isinstance(bi.get("goal"), str) and ("\n" in bi["goal"] or "\r" in bi["goal"]):
            errors.append("[basicInfo.goal] 包含换行符，必须为单行文本")
    elif "basicInfo" in data:
        errors.append("[basicInfo] 必须为对象")

    br = data.get("businessRequirements")
    if isinstance(br, dict):
        for extra in sorted(set(br.keys()) - {"flow", "rulesAndSpecial", "knowledge", "expression"}):
            errors.append(f"[businessRequirements.{extra}] 非法额外字段")
        for f in ("flow", "rulesAndSpecial"):
            v = br.get(f)
            if not isinstance(v, str) or not v.strip():
                errors.append(f"[businessRequirements.{f}] 必须为非空字符串")
        if "knowledge" not in br or not isinstance(br.get("knowledge"), str):
            errors.append('[businessRequirements.knowledge] 必须为字符串（无内容时输出 ""）')
        expr = br.get("expression")
        if isinstance(expr, dict):
            for extra in sorted(set(expr.keys()) - {"personaTone", "proactiveLevel", "extraTone"}):
                errors.append(f"[businessRequirements.expression.{extra}] 非法额外字段")
            if expr.get("personaTone") not in ALLOWED_PERSONA_TONES:
                errors.append(f"[businessRequirements.expression.personaTone] 取值不在允许枚举内：{sorted(ALLOWED_PERSONA_TONES)}")
            if expr.get("proactiveLevel") not in ALLOWED_PROACTIVE_LEVELS:
                errors.append(f"[businessRequirements.expression.proactiveLevel] 取值不在允许枚举内：{sorted(ALLOWED_PROACTIVE_LEVELS)}")
            if "extraTone" not in expr or not isinstance(expr.get("extraTone"), str):
                errors.append('[businessRequirements.expression.extraTone] 必须为字符串（无要求时输出 ""）')
        else:
            errors.append("[businessRequirements.expression] 必须为对象")
    elif "businessRequirements" in data:
        errors.append("[businessRequirements] 必须为对象")

    cr = data.get("callbackRequirements")
    if isinstance(cr, dict):
        for extra in sorted(set(cr.keys()) - {"intentTags", "presetVariables", "extractVariables"}):
            errors.append(f"[callbackRequirements.{extra}] 非法额外字段")

        tags = cr.get("intentTags")
        if not isinstance(tags, list) or len(tags) < 1:
            errors.append("[callbackRequirements.intentTags] 不可为空数组，至少需包含 1 项意向")
        else:
            seen_labels: set[str] = set()
            for i, item in enumerate(tags):
                if not isinstance(item, dict):
                    errors.append(f"[callbackRequirements.intentTags[{i}]] 必须为对象")
                    continue
                for extra in sorted(set(item.keys()) - {"label", "condition"}):
                    errors.append(f"[callbackRequirements.intentTags[{i}].{extra}] 非法额外字段")
                label, cond = item.get("label"), item.get("condition")
                if not isinstance(label, str) or not label.strip():
                    errors.append(f"[callbackRequirements.intentTags[{i}].label] 必须为非空字符串")
                else:
                    if label.strip() in seen_labels:
                        errors.append(f"[callbackRequirements.intentTags[{i}].label] 意向名称重复：{label.strip()}")
                    seen_labels.add(label.strip())
                if not isinstance(cond, str) or not cond.strip():
                    errors.append(f"[callbackRequirements.intentTags[{i}].condition] 必须为非空字符串")

        pvars = cr.get("presetVariables")
        if not isinstance(pvars, list):
            errors.append("[callbackRequirements.presetVariables] 必须为数组（无需要输出 []）")
        else:
            seen_p: set[str] = set()
            for i, item in enumerate(pvars):
                if not isinstance(item, dict):
                    errors.append(f"[callbackRequirements.presetVariables[{i}]] 必须为对象")
                    continue
                for extra in sorted(set(item.keys()) - {"name", "desc", "example"}):
                    errors.append(f"[callbackRequirements.presetVariables[{i}].{extra}] 非法额外字段")
                for f in ("name", "desc", "example"):
                    v = item.get(f)
                    if not isinstance(v, str) or not v.strip():
                        errors.append(f"[callbackRequirements.presetVariables[{i}].{f}] 必须为非空字符串")
                name = item.get("name")
                if isinstance(name, str) and name.strip():
                    if re.search(r"[\$\{\}]", name):
                        errors.append(f"[callbackRequirements.presetVariables[{i}].name] 禁止包含 $ 或 {{}}：{name}")
                    if name.strip() in seen_p:
                        errors.append(f"[callbackRequirements.presetVariables[{i}].name] 预置变量名重复：{name.strip()}")
                    seen_p.add(name.strip())

        evars = cr.get("extractVariables")
        if not isinstance(evars, list):
            errors.append("[callbackRequirements.extractVariables] 必须为数组（无需要输出 []）")
        else:
            seen_e: set[str] = set()
            for i, item in enumerate(evars):
                if not isinstance(item, dict):
                    errors.append(f"[callbackRequirements.extractVariables[{i}]] 必须为对象")
                    continue
                for extra in sorted(set(item.keys()) - {"name", "desc"}):
                    errors.append(f"[callbackRequirements.extractVariables[{i}].{extra}] 非法额外字段（禁止含抽取方式字段）")
                for f in ("name", "desc"):
                    v = item.get(f)
                    if not isinstance(v, str) or not v.strip():
                        errors.append(f"[callbackRequirements.extractVariables[{i}].{f}] 必须为非空字符串")
                name = item.get("name")
                if isinstance(name, str) and name.strip():
                    if name.strip() in seen_e:
                        errors.append(f"[callbackRequirements.extractVariables[{i}].name] 提取变量名重复：{name.strip()}")
                    seen_e.add(name.strip())
    elif "callbackRequirements" in data:
        errors.append("[callbackRequirements] 必须为对象")

    return errors


def main() -> None:
    if len(sys.argv) != 2:
        print(json.dumps({"ok": False, "error": "用法：python3 validate_requirement_spec.py <spec.json>"}, ensure_ascii=False))
        sys.exit(2)
    p = Path(sys.argv[1])
    if not p.exists():
        print(json.dumps({"ok": False, "error": f"文件不存在：{p}"}, ensure_ascii=False))
        sys.exit(2)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(json.dumps({"ok": False, "error": f"非法 JSON：{e}"}, ensure_ascii=False))
        sys.exit(2)

    errs = validate_spec(data)
    if errs:
        print(json.dumps({"ok": False, "error_count": len(errs), "errors": errs}, ensure_ascii=False, indent=2))
        sys.exit(2)

    print(json.dumps({"ok": True, "schemaVersion": "1.0", "file": str(p)}, ensure_ascii=False))
    sys.exit(0)


if __name__ == "__main__":
    main()

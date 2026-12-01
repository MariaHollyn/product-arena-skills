#!/usr/bin/env python3
"""bilingual-paper-translator 结构自检（src/selfcheck.py）

校验 result.json 的**形状**：契约字段齐全、paragraphs 逐条四件套齐备、
coverage 自洽、terminology 非空且已回扫、preserved_check 九项齐全、
uncertainties 条目可定位。

**不生成、不改写任何译文**，也不判断译得好不好（那是评审的事）。
用法:
    python3 src/selfcheck.py <result.json>
    python3 src/selfcheck.py                # 默认 examples/minimal-run/result.json
退出码: 0 = 通过；1 = 有问题。
仅依赖 Python 标准库。
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CONTRACT_FIELDS = [
    "case_id", "status", "status_reason", "language_pair", "coverage",
    "terminology", "paragraphs", "preserved_check", "uncertainties",
]

PARAGRAPH_FIELDS = [
    "id", "role", "source_anchor", "source", "translation", "basis",
    "confidence",
]

ROLES = {"heading", "body", "caption", "footnote", "reference", "boilerplate"}
STATUSES = {"success", "partial", "unable"}
CONFIDENCE = {"high", "medium", "low"}

PRESERVED_KEYS = [
    "numbers", "units", "formulas", "citations", "negation",
    "quantifiers", "hedges", "figure_table_refs", "relation",
]

BASIS_CODES = [
    "literal", "term-locked", "reordered", "sentence-split",
    "sentence-merge", "formula-kept", "caption-kept-number",
    "joined-across", "flagged",
]

# 允许留空译文的角色（参考文献与版式信息按惯例原样保留）
EMPTY_OK_ROLES = {"reference", "boilerplate"}

ANCHOR_RE = re.compile(
    r"^(?:§\d+(?:\.\d+)*¶\d+|p\d+(?:c\d+)?¶\d+)(?:\+p\d+(?:c\d+)?¶\d+)?$"
)


def fail(errors, msg):
    errors.append(msg)


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def check_contract(data, errors):
    for field in CONTRACT_FIELDS:
        if field not in data:
            fail(errors, "缺少契约字段: %s" % field)

    if not str(data.get("case_id", "")).strip():
        fail(errors, "case_id 为空（须原样回填，无则填 unknown）")

    status = data.get("status")
    if status not in STATUSES:
        fail(errors, "status 取值非法: %r（应为 %s）" % (status, sorted(STATUSES)))
    elif status in {"partial", "unable"} and not str(
            data.get("status_reason", "")).strip():
        fail(errors, "status=%s 但 status_reason 为空" % status)


def check_paragraphs(data, errors):
    paragraphs = data.get("paragraphs")
    if not isinstance(paragraphs, list) or not paragraphs:
        fail(errors, "paragraphs 不是非空数组")
        return 0

    seen_ids = {}
    seen_anchors = {}
    for index, item in enumerate(paragraphs):
        tag = "paragraphs[%d]" % index
        if not isinstance(item, dict):
            fail(errors, "%s 不是对象" % tag)
            continue
        for field in PARAGRAPH_FIELDS:
            if field not in item:
                fail(errors, "%s 缺字段 %s" % (tag, field))

        pid = item.get("id")
        if pid in seen_ids:
            fail(errors, "id 重复: %r（%s 与 paragraphs[%d]）"
                 % (pid, seen_ids.get(pid), index))
        seen_ids[pid] = tag

        role = item.get("role")
        if role not in ROLES:
            fail(errors, "%s role 非法: %r" % (tag, role))

        anchor = item.get("source_anchor", "")
        if not ANCHOR_RE.match(str(anchor)):
            fail(errors, "%s source_anchor 格式不合法: %r（示例 p2c1¶3 或 p3c2¶4+p4c1¶1）"
                 % (tag, anchor))
        elif anchor in seen_anchors:
            fail(errors, "source_anchor 重复: %r（duplicated 应为空）" % anchor)
        else:
            seen_anchors[anchor] = tag

        source = item.get("source", "")
        if not str(source).strip():
            fail(errors, "%s source 为空（须为原文逐字）" % tag)

        translation = item.get("translation", "")
        if not str(translation).strip() and role not in EMPTY_OK_ROLES:
            fail(errors, "%s translation 为空但 role=%r（只有 reference/boilerplate 可留空）"
                 % (tag, role))

        basis = str(item.get("basis", ""))
        if not basis.strip():
            fail(errors, "%s basis 为空（写不出依据 = 该段不可核验）" % tag)
        elif not any(code in basis for code in BASIS_CODES):
            fail(errors, "%s basis 未使用编码表（应从 %s 起写）" % (tag, BASIS_CODES[0]))

        if item.get("confidence") not in CONFIDENCE:
            fail(errors, "%s confidence 非法: %r" % (tag, item.get("confidence")))

    return len(paragraphs)


def check_coverage(data, count, errors):
    coverage = data.get("coverage")
    if not isinstance(coverage, dict):
        fail(errors, "coverage 不是对象")
        return

    for field in ("source_paragraphs", "translated_paragraphs"):
        if not isinstance(coverage.get(field), int):
            fail(errors, "coverage.%s 应为整数" % field)

    source_n = coverage.get("source_paragraphs")
    if isinstance(source_n, int) and source_n != count:
        fail(errors, "coverage.source_paragraphs=%d 与 paragraphs 长度 %d 不一致"
             % (source_n, count))

    for field in ("missing", "duplicated"):
        value = coverage.get(field)
        if not isinstance(value, list):
            fail(errors, "coverage.%s 应为数组" % field)
        elif value and data.get("status") == "success":
            fail(errors, "coverage.%s 非空但 status=success（应改 partial 或补齐）" % field)


def check_terminology(data, errors):
    terms = data.get("terminology")
    if not isinstance(terms, list) or not terms:
        fail(errors, "terminology 为空（硬性要求：非空）")
        return
    for index, item in enumerate(terms):
        tag = "terminology[%d]" % index
        if not isinstance(item, dict):
            fail(errors, "%s 不是对象" % tag)
            continue
        for field in ("term", "final", "first_at", "unified"):
            if field not in item:
                fail(errors, "%s 缺字段 %s" % (tag, field))
        if not str(item.get("term", "")).strip():
            fail(errors, "%s term 为空" % tag)
        if not str(item.get("final", "")).strip():
            fail(errors, "%s final 为空" % tag)
        if not ANCHOR_RE.match(str(item.get("first_at", ""))):
            fail(errors, "%s first_at 锚点格式不合法: %r"
                 % (tag, item.get("first_at")))
        if not isinstance(item.get("unified"), bool):
            fail(errors, "%s unified 应为布尔" % tag)


def check_preserved(data, errors):
    check = data.get("preserved_check")
    if not isinstance(check, dict):
        fail(errors, "preserved_check 不是对象")
        return
    for key in PRESERVED_KEYS:
        value = check.get(key)
        if value not in {"pass", "fail", "unchecked"}:
            fail(errors, "preserved_check.%s 取值非法: %r（应为 pass/fail/unchecked）"
                 % (key, value))
        elif value == "fail" and data.get("status") == "success":
            fail(errors, "preserved_check.%s=fail 但 status=success"
                         "（有 fail 必须回退重译或降为 partial）" % key)
    extra = set(check) - set(PRESERVED_KEYS)
    if extra:
        fail(errors, "preserved_check 含未定义检查项: %s" % sorted(extra))


def check_uncertainties(data, errors):
    items = data.get("uncertainties")
    if not isinstance(items, list):
        fail(errors, "uncertainties 应为数组（可为空）")
        return
    for index, item in enumerate(items):
        tag = "uncertainties[%d]" % index
        if not isinstance(item, dict):
            fail(errors, "%s 不是对象" % tag)
            continue
        for field in ("location", "issue", "handling", "needs_human"):
            if field not in item:
                fail(errors, "%s 缺字段 %s" % (tag, field))
        if not str(item.get("location", "")).strip():
            fail(errors, "%s location 为空（须可定位到锚点）" % tag)
        if not isinstance(item.get("needs_human"), bool):
            fail(errors, "%s needs_human 应为布尔" % tag)


def main(argv):
    path = argv[1] if len(argv) > 1 else os.path.join(
        ROOT, "examples", "minimal-run", "result.json")
    log = ["bilingual-paper-translator 结构自检", "目标: %s" % path]

    try:
        data = load(path)
    except OSError as exc:
        log.append("[FAIL] 无法读取: %s" % exc)
        print("\n".join(log))
        return 1
    except json.JSONDecodeError as exc:
        log.append("[FAIL] JSON 解析失败: %s" % exc)
        print("\n".join(log))
        return 1

    if not isinstance(data, dict):
        log.append("[FAIL] 顶层不是对象")
        print("\n".join(log))
        return 1

    errors = []
    check_contract(data, errors)
    count = check_paragraphs(data, errors)
    check_coverage(data, count, errors)
    check_terminology(data, errors)
    check_preserved(data, errors)
    check_uncertainties(data, errors)

    log.append("段落数: %d" % count)
    if errors:
        log.append("[FAIL] %d 处问题:" % len(errors))
        log.extend("  - %s" % item for item in errors)
        print("\n".join(log))
        return 1

    log.append("[OK] 契约字段齐全、段落四件套齐备、coverage 自洽、"
               "术语表非空、九项检查齐全、不确定项可定位")
    log.append("注：本自检只验结构，不判断译文质量与术语译法是否正确。")
    print("\n".join(log))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
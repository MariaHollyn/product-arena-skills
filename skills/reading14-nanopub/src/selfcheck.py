#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""断言化 Skill 的结构自检（纯标准库）。

**只验结构，不生成内容**：本脚本绝不产生断言文本、证据片段或断言拆解——
那些由加载 SKILL.md 的 Agent 按流程完成。这里只检查 result.json 是否满足
输出契约、双向引用是否一致、枚举是否合法、是否存在占位符残留。

用法:
    python3 src/selfcheck.py /app/output/result.json [--case /input/case.json]
    python3 src/selfcheck.py --selftest          # 用内置示意数据自检脚本本身

退出码: 0 = 通过（可有 WARN）；1 = 有 FAIL。
"""
import json
import os
import re
import sys

DEFAULT_CONTRACT = [
    "case_id", "status", "status_reason", "document_type", "source",
    "assertions", "evidence", "quality_report", "uncertainties",
]

ASSERTION_FIELDS = ["assertion_id", "text", "subject", "predicate", "object",
                    "conditions", "polarity", "evidence_class", "evidence_ids",
                    "source_section"]
EVIDENCE_FIELDS = ["evidence_id", "snippet", "source_location",
                   "supports_assertion_ids", "language"]
SOURCE_FIELDS = ["paper_id", "title", "authors", "year", "version"]

CHECKS = ["atomicity", "scope_preserved", "evidence_sufficient",
          "evidence_minimal", "relation_correct", "subject_correct",
          "provenance_complete"]

ENUMS = {
    "status": {"success", "partial", "unable"},
    "polarity": {"positive", "negative"},
    "evidence_class": {"direct", "inferred"},
    "check_result": {"pass", "fail", "not_applicable"},
}

PLACEHOLDER = re.compile(r"(<[^>]{0,80}>|TODO|TBD|待补|N/A|占位)")
PRONOUN = re.compile(r"\b(it|they|this|these|those|该方法|该材料|上述)\b", re.I)
BAD_PREDICATE = {"causes"}
RELATION_WORDS = re.compile(r"\b(associated|c correlated|correlation)\w*", re.I)

FAIL, WARN, OK = [], [], []


def load_contract(case_path):
    if not case_path or not os.path.exists(case_path):
        return list(DEFAULT_CONTRACT)
    try:
        case = json.load(open(case_path, encoding="utf-8"))
    except (OSError, ValueError) as exc:
        WARN.append("case.json 无法解析: %s" % exc)
        return list(DEFAULT_CONTRACT)
    raw = case.get("output_contract")
    fields = list(DEFAULT_CONTRACT)
    if isinstance(raw, list):
        for item in raw:
            name = item if isinstance(item, str) else (
                item.get("field") or item.get("name") if isinstance(item, dict) else None)
            if isinstance(name, str) and name not in fields:
                fields.append(name)
    elif isinstance(raw, dict):
        for name in raw:
            if name not in fields:
                fields.append(name)
    return fields


def check_required(result, contract):
    missing = [f for f in contract if f not in result]
    if missing:
        FAIL.append("缺少契约字段: %s" % ", ".join(missing))
    else:
        OK.append("契约字段齐全 (%d 项)" % len(contract))


def check_status(result):
    status = result.get("status")
    if status not in ENUMS["status"]:
        FAIL.append("status 非法: %r" % (status,))
    elif status in ("partial", "unable") and not str(result.get("status_reason") or "").strip():
        FAIL.append("status=%s 但 status_reason 为空" % status)
    else:
        OK.append("status 合法: %s" % status)


def as_list(value):
    return value if isinstance(value, list) else []


def check_assertions(result):
    rows = as_list(result.get("assertions"))
    if not rows:
        FAIL.append("assertions 为空或不是数组（核心产物缺失）")
        return
    if not isinstance(result.get("assertions"), list):
        FAIL.append("assertions 不是数组")
        return
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            FAIL.append("assertions[%d] 不是对象" % i)
            continue
        absent = [f for f in ASSERTION_FIELDS if f not in row]
        if absent:
            FAIL.append("assertions[%d] 缺字段: %s" % (i, ", ".join(absent)))
        if row.get("polarity") not in ENUMS["polarity"]:
            FAIL.append("assertions[%d] polarity 非法: %r" % (i, row.get("polarity")))
        if row.get("evidence_class") not in ENUMS["evidence_class"]:
            FAIL.append("assertions[%d] evidence_class 非法: %r"
                        % (i, row.get("evidence_class")))
        if not as_list(row.get("evidence_ids")):
            FAIL.append("assertions[%s] evidence_ids 为空（每条断言必须绑证据）"
                        % (row.get("assertion_id"),))
        text = str(row.get("text") or "")
        if not text.strip():
            FAIL.append("assertions[%s] text 为空" % (row.get("assertion_id"),))
        elif PLACEHOLDER.search(text):
            FAIL.append("assertions[%s] text 含占位符/未替换模板" % (row.get("assertion_id"),))
        elif PRONOUN.search(text):
            WARN.append("assertions[%s] text 可能含未还原代词: %r"
                        % (row.get("assertion_id"), PRONOUN.search(text).group(0)))
        if not isinstance(row.get("conditions"), list):
            FAIL.append("assertions[%s] conditions 应为数组" % (row.get("assertion_id"),))
        if str(row.get("predicate")) == "causes" and "cause" not in text.lower():
            WARN.append("assertions[%s] predicate=causes，请确认原文非 `associated with`"
                        % (row.get("assertion_id"),))
    if rows and not [r for r in rows if isinstance(r, dict)
                     and [f for f in ASSERTION_FIELDS if f not in r]]:
        OK.append("assertions 条目字段齐全 (%d 条)" % len(rows))


def check_evidence(result):
    rows = as_list(result.get("evidence"))
    if not isinstance(result.get("evidence"), list):
        FAIL.append("evidence 不是数组")
        return
    if not rows:
        FAIL.append("evidence 为空或不是数组（核心产物缺失）")
        return
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            FAIL.append("evidence[%d] 不是对象" % i)
            continue
        absent = [f for f in EVIDENCE_FIELDS if f not in row]
        if absent:
            FAIL.append("evidence[%d] 缺字段: %s" % (i, ", ".join(absent)))
        snippet = str(row.get("snippet") or "")
        if not snippet.strip():
            FAIL.append("evidence[%s] snippet 为空" % (row.get("evidence_id"),))
        elif PLACEHOLDER.search(snippet):
            FAIL.append("evidence[%s] snippet 含占位符" % (row.get("evidence_id"),))
        if len(snippet) > 900:
            WARN.append("evidence[%s] snippet 过长 (%d 字符)，可能不低于最小"
                        % (row.get("evidence_id"), len(snippet)))
        loc = str(row.get("source_location") or "")
        if not loc.strip():
            FAIL.append("evidence[%s] source_location 为空（不可定位）" % (row.get("evidence_id"),))
        elif not re.search(r"(§|JATS|line|Table|Fig|¶|\d)", loc):
            FAIL.append("evidence[%s] source_location 不可定位: %r"
                        % (row.get("evidence_id"), loc))
        if not as_list(row.get("supports_assertion_ids")):
            FAIL.append("evidence[%s] supports_assertion_ids 为空"
                        % (row.get("evidence_id"),))
    if rows and not [r for r in rows if isinstance(r, dict)
                     and [f for f in EVIDENCE_FIELDS if f not in r]]:
        OK.append("evidence 条目字段齐全 (%d 条)" % len(rows))


def check_bidirectional(result):
    assertions = [r for r in as_list(result.get("assertions")) if isinstance(r, dict)]
    evidence = [r for r in as_list(result.get("evidence")) if isinstance(r, dict)]
    a_ids = {r.get("assertion_id") for r in assertions}
    e_ids = {r.get("evidence_id") for r in evidence}
    if len(a_ids) != len(assertions):
        FAIL.append("assertion_id 有重复")
    if len(e_ids) != len(evidence):
        FAIL.append("evidence_id 有重复")

    for row in assertions:
        aid = row.get("assertion_id")
        for eid in as_list(row.get("evidence_ids")):
            if eid not in e_ids:
                FAIL.append("assertions[%s] 引用不存在的 evidence_id %r" % (aid, eid))
                continue
            target = next(e for e in evidence if e.get("evidence_id") == eid)
            if aid not in as_list(target.get("supports_assertion_ids")):
                FAIL.append("双向引用不一致：%s 引用 %s，但 %s 未回指"
                            % (aid, eid, eid))
    for row in evidence:
        eid = row.get("evidence_id")
        for aid in as_list(row.get("supports_assertion_ids")):
            if aid not in a_ids:
                FAIL.append("evidence[%s] 支撑不存在的 assertion_id %r" % (eid, aid))
    orphan = sorted(x for x in e_ids if x not in
                    {e for r in assertions for e in as_list(r.get("evidence_ids"))})
    if orphan:
        WARN.append("以下 evidence 未被任何断言引用: %s" % orphan)
    if not [x for x in FAIL if "双向" in x or "不存在" in x]:
        OK.append("断言与证据双向引用一致 (A%d / E%d)" % (len(a_ids), len(e_ids)))


def check_source(result):
    src = result.get("source")
    if not isinstance(src, dict):
        FAIL.append("source 缺失或不是对象（溯源链断裂）")
        return
    absent = [f for f in SOURCE_FIELDS if f not in src]
    if absent:
        FAIL.append("source 缺字段: %s" % ", ".join(absent))
    if not src.get("paper_id"):
        WARN.append("source.paper_id 为空（应填 DOI 或内部 id，缺失需进 uncertainties）")
    if not isinstance(src.get("authors"), list):
        FAIL.append("source.authors 应为数组（缺失用 []）")
    if src.get("version") in (None, ""):
        FAIL.append("source.version 为空（未知时应填 unknown）")
    if not src.get("retrieved_from"):
        WARN.append("source.retrieved_from 为空")
    if src.get("paper_id"):
        OK.append("source 元数据存在 (paper_id=%s)" % src.get("paper_id"))


def check_quality(result):
    report = result.get("quality_report")
    if not isinstance(report, dict):
        FAIL.append("quality_report 缺失或不是对象")
        return
    checks = as_list(report.get("checks"))
    if not checks:
        FAIL.append("quality_report.checks 为空（必须覆盖 7 项检查）")
        return
    names = [c.get("check") for c in checks if isinstance(c, dict)]
    missing = [c for c in CHECKS if c not in names]
    if missing:
        FAIL.append("quality_report 缺检查项: %s" % ", ".join(missing))
    for c in checks:
        if not isinstance(c, dict):
            continue
        if c.get("result") not in ENUMS["check_result"]:
            FAIL.append("quality_report[%s] result 非法: %r" % (c.get("check"), c.get("result")))
        basis = str(c.get("basis") or "").strip()
        if not basis:
            FAIL.append("quality_report[%s] basis 为空（需具体判据）" % (c.get("check"),))
        elif len(basis) < 8:
            WARN.append("quality_report[%s] basis 过短，可能不是具体判据" % (c.get("check"),))
        elif basis in ("已检查", "OK", "通过", "无问题"):
            WARN.append("quality_report[%s] basis 是套话，需写具体判据" % (c.get("check"),))
    if not missing:
        OK.append("quality_report 覆盖 7 项检查 (%d 条记录)" % len(checks))
    if report.get("assertion_count") is not None:
        actual = len(as_list(result.get("assertions")))
        if report.get("assertion_count") != actual:
            WARN.append("quality_report.assertion_count=%s 与实际 %d 条不一致"
                        % (report.get("assertion_count"), actual))


def check_uncertainties(result):
    if "uncertainties" not in result:
        FAIL.append("缺 uncertainties 字段（无不确定项时应为空数组）")
    elif not isinstance(result["uncertainties"], list):
        FAIL.append("uncertainties 不是数组")
    else:
        OK.append("uncertainties 存在 (%d 条)" % len(result["uncertainties"]))


def run(result, case_path=None):
    if not isinstance(result, dict):
        FAIL.append("result 不是 JSON 对象")
        return
    contract = load_contract(case_path)
    check_required(result, contract)
    if not result.get("case_id"):
        FAIL.append("case_id 为空（应原样回填；无则 unknown）")
    check_status(result)
    check_assertions(result)
    check_evidence(result)
    check_bidirectional(result)
    check_source(result)
    check_quality(result)
    check_uncertainties(result)


def main(argv):
    global FAIL, WARN, OK
    if "--selftest" in argv:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "examples", "minimal-run", "result.json")
        FAIL, WARN, OK = [], [], []
        run(json.load(open(path, encoding="utf-8")), None)
        print("=== selftest（内置示意输出）===")
        for line in OK:
            print("[OK]   " + line)
        for line in WARN:
            print("[WARN] " + line)
        for line in FAIL:
            print("[FAIL] " + line)
        print("结果: %d OK / %d WARN / %d FAIL" % (len(OK), len(WARN), len(FAIL)))
        return 0 if not FAIL else 1

    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        print("用法: python3 src/selfcheck.py <result.json> [--case case.json]")
        return 2
    case_path = None
    if "--case" in argv and argv.index("--case") + 1 < len(argv):
        case_path = argv[argv.index("--case") + 1]
    try:
        result = json.load(open(args[0], encoding="utf-8"))
    except OSError as exc:
        print("[FAIL] 无法读取 %s: %s" % (args[0], exc))
        return 1
    except ValueError as exc:
        print("[FAIL] JSON 解析失败: %s" % exc)
        return 1

    FAIL, WARN, OK = [], [], []
    run(result, case_path)
    print("=== nanopub-assertionizer 结构自检 ===")
    print("目标: %s" % args[0])
    for line in OK:
        print("[OK]   " + line)
    for line in WARN:
        print("[WARN] " + line)
    for line in FAIL:
        print("[FAIL] " + line)
    print("结果: %d OK / %d WARN / %d FAIL" % (len(OK), len(WARN), len(FAIL)))
    print("提示: 本脚本只验结构；断言是否正确、证据是否真支撑由评审判定。")
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
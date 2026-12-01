#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""知识图谱 Skill 的结构自检（纯标准库）。

**只验结构，不生成内容**：本脚本绝不产生节点、边或查询结果——
那些由加载 SKILL.md 的 Agent 按流程完成。这里只检查 result.json 是否满足
输出契约、节点/边/锚点/查询的引用是否自洽、是否存在悬空 id 或占位符残留。

用法:
    python3 src/selfcheck.py /app/output/result.json [--case /input/case.json]
    python3 src/selfcheck.py --selftest      # 用内置示意数据自检脚本本身

退出码: 0 = 通过（可有 WARN）；1 = 有 FAIL。
"""
import json
import os
import re
import sys

DEFAULT_CONTRACT = [
    "case_id", "status", "status_reason", "sources", "nodes", "edges",
    "alias_record", "queries", "conflicts", "undetermined_relations",
    "uncertainties",
]

NODE_TYPES = {"researcher", "material", "method", "task", "metric", "finding"}
PREDICATES = {"uses", "produces", "measures", "improves", "reduces",
              "outperforms", "compares_with", "supports", "contradicts",
              "part_of", "applied_to", "requires", "reports",
              "associated_with", "causes"}
STRENGTHS = {"direct", "inferred"}
DIRECTIONS = {"subject_to_object", "bidirectional"}
QUERY_TYPES = {"neighborhood", "path", "aggregate", "compare", "alias"}
ALIAS_ACTIONS = {"merge", "keep_distinct", "uncertain"}

PLACEHOLDER = re.compile(r"(<[^>]{1,80}>|TODO|TBD|待补|占位)")
# 页码式 location：输入多为 JATS/章节体系，出现 "p.12 / Page 12" 多半是编造
FAKE_PAGE = re.compile(r"(?:\bpp?\.\s*\d|\bPage\s*\d|第\s*\d+\s*页)", re.IGNORECASE)

FAIL, WARN, OK = [], [], []


def load_contract(case_path):
    if not case_path or not os.path.exists(case_path):
        return list(DEFAULT_CONTRACT)
    try:
        with open(case_path, encoding="utf-8") as fh:
            case = json.load(fh)
    except (OSError, ValueError) as exc:
        WARN.append("case.json 无法解析: %s" % exc)
        return list(DEFAULT_CONTRACT)
    raw = case.get("output_contract") if isinstance(case, dict) else None
    fields = list(DEFAULT_CONTRACT)
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, str):
                name = item
            elif isinstance(item, dict):
                name = item.get("field") or item.get("name")
            else:
                name = None
            if isinstance(name, str) and name and name not in fields:
                fields.append(name)
    elif isinstance(raw, dict):
        for name in raw:
            if isinstance(name, str) and name not in fields:
                fields.append(name)
    return fields


def as_list(value):
    return value if isinstance(value, list) else []


def blank(value):
    return not str(value if value is not None else "").strip()


def check_required(result, contract):
    missing = [f for f in contract if f not in result]
    if missing:
        FAIL.append("缺少契约字段: %s" % ", ".join(missing))
    else:
        OK.append("契约字段齐全 (%d 项)" % len(contract))


def check_status(result):
    status = result.get("status")
    if status not in ("success", "partial", "unable"):
        FAIL.append("status 非法: %r" % (status,))
    elif status in ("partial", "unable") and blank(result.get("status_reason")):
        FAIL.append("status=%s 但 status_reason 为空" % status)
    else:
        OK.append("status 合法: %s" % status)


def check_sources(result):
    rows = result.get("sources")
    if not isinstance(rows, list):
        FAIL.append("sources 不是数组")
        return
    if not rows:
        FAIL.append("sources 为空（至少需要一篇论文的来源记录）")
        return
    seen = set()
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            FAIL.append("sources[%d] 不是对象" % i)
            continue
        for field in ("paper_id", "title", "authors", "year", "version",
                      "location_scheme", "retrieved_from"):
            if field not in row:
                FAIL.append("sources[%d] 缺字段: %s" % (i, field))
        pid = row.get("paper_id")
        if blank(pid):
            FAIL.append("sources[%d] paper_id 为空" % i)
        elif pid in seen:
            FAIL.append("sources 中 paper_id 重复: %r" % (pid,))
        else:
            seen.add(pid)
        if blank(row.get("version")):
            FAIL.append("sources[%r] version 为空（未知应填 unknown）" % (pid,))
        if not isinstance(row.get("authors"), list):
            FAIL.append("sources[%r] authors 应为数组" % (pid,))
    OK.append("sources 已检查 (%d 篇)" % len(rows))


def check_nodes(result):
    rows = result.get("nodes")
    if not isinstance(rows, list):
        FAIL.append("nodes 不是数组")
        return set()
    if not rows:
        FAIL.append("nodes 为空（核心产物缺失）")
        return set()
    ids, bad = set(), 0
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            FAIL.append("nodes[%d] 不是对象" % i)
            continue
        for field in ("id", "type", "canonical_name", "aliases", "source_anchors"):
            if field not in row:
                FAIL.append("nodes[%d] 缺字段: %s" % (i, field))
        nid = row.get("id")
        if blank(nid):
            FAIL.append("nodes[%d] id 为空" % i)
        elif nid in ids:
            FAIL.append("node id 重复: %r" % (nid,))
        else:
            ids.add(nid)
        if row.get("type") not in NODE_TYPES:
            FAIL.append("nodes[%r] type 非法: %r（应为 6 类之一）" % (nid, row.get("type")))
        name = str(row.get("canonical_name") or "")
        if not name.strip():
            FAIL.append("nodes[%r] canonical_name 为空" % (nid,))
        elif PLACEHOLDER.search(name):
            FAIL.append("nodes[%r] canonical_name 含占位符" % (nid,))
        if not isinstance(row.get("aliases"), list):
            FAIL.append("nodes[%r] aliases 应为数组" % (nid,))
        anchors = row.get("source_anchors")
        if not isinstance(anchors, list) or not anchors:
            FAIL.append("nodes[%r] 缺 source_anchors（每个节点必须可回溯）" % (nid,))
            bad += 1
            continue
        for j, anchor in enumerate(anchors):
            if not isinstance(anchor, dict):
                FAIL.append("nodes[%r].source_anchors[%d] 不是对象" % (nid, j))
                bad += 1
                continue
            for field in ("paper_id", "location", "snippet"):
                if blank(anchor.get(field)):
                    FAIL.append("nodes[%r].source_anchors[%d].%s 为空" % (nid, j, field))
                    bad += 1
            if PLACEHOLDER.search(str(anchor.get("snippet") or "")):
                FAIL.append("nodes[%r].source_anchors[%d].snippet 含占位符" % (nid, j))
            if FAKE_PAGE.search(str(anchor.get("location") or "")):
                WARN.append("nodes[%r] location 出现页码样式 %r，确认输入确实提供页码"
                            % (nid, anchor.get("location")))
    if not bad:
        OK.append("nodes 结构与锚点齐全 (%d 个节点)" % len(ids))
    return ids


def check_edges(result, node_ids):
    rows = result.get("edges")
    if not isinstance(rows, list):
        FAIL.append("edges 不是数组")
        return set()
    if not rows:
        FAIL.append("edges 为空（核心产物缺失）")
        return set()
    ids, bad = set(), 0
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            FAIL.append("edges[%d] 不是对象" % i)
            continue
        for field in ("id", "subject", "predicate", "object", "direction",
                      "conditions", "evidence"):
            if field not in row:
                FAIL.append("edges[%d] 缺字段: %s" % (i, field))
        eid = row.get("id")
        if blank(eid):
            FAIL.append("edges[%d] id 为空" % i)
        elif eid in ids:
            FAIL.append("edge id 重复: %r" % (eid,))
        else:
            ids.add(eid)
        for side in ("subject", "object"):
            if row.get(side) not in node_ids:
                FAIL.append("edges[%r] %s 指向不存在的节点 %r"
                            % (eid, side, row.get(side)))
                bad += 1
        pred = str(row.get("predicate") or "")
        if pred not in PREDICATES and not pred.startswith("other:"):
            FAIL.append("edges[%r] predicate 非法: %r（受控词表或 other:<动词>）"
                        % (eid, pred))
        if row.get("direction") not in DIRECTIONS:
            FAIL.append("edges[%r] direction 非法: %r" % (eid, row.get("direction")))
        if not isinstance(row.get("conditions"), list):
            FAIL.append("edges[%r] conditions 应为数组" % (eid,))
        ev = row.get("evidence")
        if not isinstance(ev, dict):
            FAIL.append("edges[%r] evidence 缺失或非对象（无证据不得建边）" % (eid,))
            bad += 1
            continue
        for field in ("paper_id", "location", "snippet", "strength"):
            if blank(ev.get(field)):
                FAIL.append("edges[%r].evidence.%s 为空" % (eid, field))
                bad += 1
        if ev.get("strength") not in STRENGTHS:
            FAIL.append("edges[%r].evidence.strength 非法: %r（应为 direct/inferred，"
                        "contextual 不得建边）" % (eid, ev.get("strength")))
            bad += 1
        if PLACEHOLDER.search(str(ev.get("snippet") or "")):
            FAIL.append("edges[%r].evidence.snippet 含占位符" % (eid,))
        if FAKE_PAGE.search(str(ev.get("location") or "")):
            WARN.append("edges[%r] location 出现页码样式 %r，确认输入确实提供页码"
                        % (eid, ev.get("location")))
    if not bad:
        OK.append("edges 结构与证据齐全 (%d 条边)" % len(ids))
    return ids


def check_alias(result, node_ids):
    rows = result.get("alias_record")
    if not isinstance(rows, list):
        FAIL.append("alias_record 不是数组")
        return
    bad = 0
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            FAIL.append("alias_record[%d] 不是对象" % i)
            continue
        for field in ("action", "node_ids", "basis", "confidence"):
            if field not in row:
                FAIL.append("alias_record[%d] 缺字段: %s" % (i, field))
        act = row.get("action")
        if act not in ALIAS_ACTIONS:
            FAIL.append("alias_record[%d] action 非法: %r" % (i, act))
            bad += 1
        basis = str(row.get("basis") or "").strip()
        if not basis:
            FAIL.append("alias_record[%d] basis 为空（合并必须可解释）" % i)
        elif len(basis) < 10:
            WARN.append("alias_record[%d] basis 过短，需写清四要素依据" % i)
        if row.get("confidence") not in ("high", "medium", "low"):
            FAIL.append("alias_record[%d] confidence 非法: %r" % (i, row.get("confidence")))
        members = as_list(row.get("node_ids"))
        for nid in members:
            if nid not in node_ids:
                FAIL.append("alias_record[%d] 引用不存在的节点 %r" % (i, nid))
                bad += 1
        if act == "merge":
            if not row.get("canonical_id"):
                FAIL.append("alias_record[%d] action=merge 但 canonical_id 为空" % i)
            elif row.get("canonical_id") not in node_ids:
                FAIL.append("alias_record[%d] canonical_id 不在 nodes 中" % i)
            if len(members) < 2:
                WARN.append("alias_record[%d] merge 但 node_ids 少于 2 个" % i)
    if not bad:
        OK.append("alias_record 结构与依据齐全 (%d 条)" % len(rows))


def check_queries(result, node_ids, edge_ids):
    rows = result.get("queries")
    if not isinstance(rows, list):
        FAIL.append("queries 不是数组")
        return
    if len(rows) < 3:
        FAIL.append("queries 仅 %d 个（要求至少 3 个真实查询）" % len(rows))
    types, bad = set(), 0
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            FAIL.append("queries[%d] 不是对象" % i)
            continue
        for field in ("query_id", "query", "query_type", "result_node_ids",
                      "result_edge_ids", "answer", "undetermined"):
            if field not in row:
                FAIL.append("queries[%d] 缺字段: %s" % (i, field))
        qid = row.get("query_id")
        qtype = row.get("query_type")
        if qtype not in QUERY_TYPES:
            FAIL.append("queries[%r] query_type 非法: %r" % (qid, qtype))
        else:
            types.add(qtype)
        text = str(row.get("query") or "")
        if not text.strip():
            FAIL.append("queries[%r] query 为空" % (qid,))
        elif PLACEHOLDER.search(text):
            FAIL.append("queries[%r] query 含占位符" % (qid,))
        for nid in as_list(row.get("result_node_ids")):
            if nid not in node_ids:
                FAIL.append("queries[%r] 结果含不存在节点 %r" % (qid, nid))
                bad += 1
        for eid in as_list(row.get("result_edge_ids")):
            if eid not in edge_ids:
                FAIL.append("queries[%r] 结果含不存在边 %r" % (qid, eid))
                bad += 1
        if not as_list(row.get("result_node_ids")):
            WARN.append("queries[%r] result_node_ids 为空（查询应至少返回节点）" % (qid,))
        if blank(row.get("answer")):
            FAIL.append("queries[%r] answer 为空" % (qid,))
        if "undetermined" not in row:
            FAIL.append("queries[%r] 缺 undetermined 字段（无则填空串并说明）" % (qid,))
        elif not str(row.get("undetermined") or "").strip():
            WARN.append("queries[%r] undetermined 为空，确认查询所有部分都被图谱回答" % (qid,))
    if len(rows) >= 3 and len(types) < 2:
        WARN.append("queries 类型单一 (%s)，建议覆盖不同类型"
                    % (", ".join(sorted(types)) or "-"))
    if not bad and len(rows) >= 3:
        OK.append("queries 结构齐全且 id 均可解析 (%d 个)" % len(rows))


def check_conflicts(result, node_ids, edge_ids):
    rows = result.get("conflicts")
    if not isinstance(rows, list):
        FAIL.append("conflicts 不是数组（无则用 []）")
        return
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            FAIL.append("conflicts[%d] 不是对象" % i)
            continue
        for field in ("conflict_id", "node_ids", "edge_ids", "description", "resolution"):
            if field not in row:
                FAIL.append("conflicts[%d] 缺字段: %s" % (i, field))
        for nid in as_list(row.get("node_ids")):
            if nid not in node_ids:
                FAIL.append("conflicts[%d] 引用不存在的节点 %r" % (i, nid))
        for eid in as_list(row.get("edge_ids")):
            if eid not in edge_ids:
                FAIL.append("conflicts[%d] 引用不存在的边 %r" % (i, eid))
        if blank(row.get("resolution")):
            FAIL.append("conflicts[%d] resolution 为空" % i)
    OK.append("conflicts 已检查 (%d 条)" % len(rows))


def check_undetermined(result, node_ids):
    rows = result.get("undetermined_relations")
    if not isinstance(rows, list):
        FAIL.append("undetermined_relations 不是数组（无则用 []）")
        return
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            FAIL.append("undetermined_relations[%d] 不是对象" % i)
            continue
        for field in ("subject", "object", "candidate_predicate", "why_undetermined"):
            if field not in row:
                FAIL.append("undetermined_relations[%d] 缺字段: %s" % (i, field))
        for side in ("subject", "object"):
            if row.get(side) not in node_ids:
                FAIL.append("undetermined_relations[%d] %s 指向不存在的节点 %r"
                            % (i, side, row.get(side)))
        if blank(row.get("why_undetermined")):
            FAIL.append("undetermined_relations[%d] why_undetermined 为空" % i)
    OK.append("undetermined_relations 已检查 (%d 条)" % len(rows))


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
    if blank(result.get("case_id")):
        FAIL.append("case_id 为空（应原样回填；无则填 unknown）")
    check_status(result)
    check_sources(result)
    node_ids = check_nodes(result)
    edge_ids = check_edges(result, node_ids)
    check_alias(result, node_ids)
    check_queries(result, node_ids, edge_ids)
    check_conflicts(result, node_ids, edge_ids)
    check_undetermined(result, node_ids)
    check_uncertainties(result)


def report(target):
    print("=== literature-kg-builder 结构自检 ===")
    if target:
        print("目标: %s" % target)
    for line in OK:
        print("[OK]   " + line)
    for line in WARN:
        print("[WARN] " + line)
    for line in FAIL:
        print("[FAIL] " + line)
    print("结果: %d OK / %d WARN / %d FAIL" % (len(OK), len(WARN), len(FAIL)))
    print("提示: 本脚本只验结构；实体是否真实、边是否被证据支撑由评审判定。")


def main(argv):
    global FAIL, WARN, OK
    if "--selftest" in argv:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "examples", "minimal-run", "result.json")
        try:
            with open(path, encoding="utf-8") as fh:
                sample = json.load(fh)
        except (OSError, ValueError) as exc:
            print("[FAIL] 无法读取自检样例 %s: %s" % (path, exc))
            return 1
        FAIL, WARN, OK = [], [], []
        run(sample, None)
        report(path)
        return 0 if not FAIL else 1

    positional = [a for a in argv[1:] if not a.startswith("--")]
    if not positional:
        print("用法: python3 src/selfcheck.py <result.json> [--case <case.json>]")
        print("      python3 src/selfcheck.py --selftest")
        return 2
    case_path = None
    if "--case" in argv:
        idx = argv.index("--case")
        if idx + 1 < len(argv):
            case_path = argv[idx + 1]
    try:
        with open(positional[0], encoding="utf-8") as fh:
            result = json.load(fh)
    except OSError as exc:
        print("[FAIL] 无法读取 %s: %s" % (positional[0], exc))
        return 1
    except ValueError as exc:
        print("[FAIL] JSON 解析失败: %s" % exc)
        return 1

    FAIL, WARN, OK = [], [], []
    run(result, case_path)
    report(positional[0])
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
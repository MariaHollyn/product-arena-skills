#!/usr/bin/env python3
"""结构自检：校验 result.json 是否满足本 Skill 的输出契约。

只检查结构（字段是否齐全、类型是否正确、条目是否为空），
不判断内容质量，也不生成任何交付文本。

用法:
    python src/selfcheck.py /app/output/result.json
退出码: 0 = 通过, 1 = 有结构问题
"""
import json
import sys

REQUIRED = ['case_id', 'status', 'status_reason']
LIST_FIELDS = ['uncertainties']


def check(obj):
    problems = []
    for k in REQUIRED:
        if k not in obj:
            problems.append("缺少字段: %s" % k)
    for k in LIST_FIELDS:
        v = obj.get(k)
        if v is None:
            problems.append("字段为空: %s" % k)
        elif not isinstance(v, list):
            problems.append("字段应为数组: %s" % k)
        elif len(v) == 0 and k in []:
            problems.append("数组不能为空: %s" % k)
    st = obj.get("status")
    if st not in ("success", "partial", "unable"):
        problems.append("status 必须是 success/partial/unable，当前为 %r" % (st,))
    if st in ("partial", "unable") and not str(obj.get("status_reason") or "").strip():
        problems.append("status=%s 时必须填写 status_reason" % st)
    if not str(obj.get("case_id") or "").strip():
        problems.append("case_id 必须原样回填")
    return problems


def main():
    if len(sys.argv) < 2:
        print("用法: python src/selfcheck.py <result.json>")
        return 2
    p = sys.argv[1]
    try:
        obj = json.loads(Path(p).read_text(encoding="utf-8")) if False else json.loads(
            open(p, encoding="utf-8").read())
    except Exception as e:
        print("无法读取/解析 JSON: %s" % e)
        return 1
    problems = check(obj)
    if problems:
        print("结构自检未通过 (%d 项):" % len(problems))
        for x in problems:
            print("  -", x)
        return 1
    print("结构自检通过：字段齐全、类型正确。内容质量仍需人工或评审确认。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

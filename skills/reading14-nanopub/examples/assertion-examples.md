# 断言化示例（标注为示例，非正式案例）

> 以下均为**示意**，用来说明拆解逻辑与字段写法，**不冒充正式评测结果**，
> 也不是预制答案。正式运行时必须读真实 `/input/case.json`。

## 1 一句两命题 → 必须拆（`atomicity`）

- 原文：`The N-doped sample degraded 92% of the dye within 60 min, and the
  undoped sample degraded only 48% in the same period.`
- ❌ 一条：`text: "N-doped degraded 92% and undoped degraded 48%."`
- ✅ 两条：
  - `A1: The N-doped TiO2 sample degraded 92% of the dye within 60 min under visible light.`
    （`subject: N-doped TiO2 sample`, `predicate: decreases`, `object: dye concentration`,
    `qualifier: "92% within 60 min"`, `conditions: ["visible light"]`, `direct`）
  - `A2: The undoped anatase sample degraded 48% of the dye within 60 min under visible light.`
    （同结构，`qualifier: "48% within 60 min"`，`direct`）

> 两条各自可独立判真假，所以拆；若原文只给比值（2.6 倍）则只抽比较断言，不要编绝对数。

## 2 条件丢失 → `scope_preserved: fail`

- 原文：`In HepG2 cells under hypoxic conditions, compound 7 reduced HIF-1α by 62%.`
- ❌ `A3: Compound 7 reduces HIF-1α by 62%.`（丢了细胞系与缺氧条件）
- ✅ `A3: Compound 7 reduced HIF-1α by 62% in HepG2 cells under hypoxic conditions.`
  （`conditions: ["HepG2 cells","hypoxic conditions"]`, `qualifier: "62%"`, `direct`）

## 3 相关 vs 因果 → `relation_correct: fail`

- 原文：`Higher baseline CRP was associated with slower recovery (p = 0.003).`
- ❌ `A4: Higher baseline CRP causes slower recovery.`（`causes`，升级）
- ✅ `A4: Higher baseline CRP was associated with slower recovery.`
  （`predicate: associated_with`, `qualifier: "p = 0.003"`, `direct`）
- 若作者在讨论段写 `we speculate that CRP may slow recovery` →
  可抽 `A5: CRP may slow recovery.`（`predicate: causes`? **不**，
  用 `other:may_slow`，`evidence_class: inferred`，`note: 原文为推测性表述 speculate/may`）

## 4 综述转述 → 只能断言「转述」（`subject_correct`）

- 原文：`Previous studies have shown that N doping narrows the band gap of TiO2 [5].`
- ✅ `A6: Previous studies reported that N doping narrows the band gap of TiO2.`
  （`subject: previous studies`, `predicate: reports`, `direct`）
- ❌ `A6: N doping narrows the band gap of TiO2.`（标 `direct` 且证据只取本文转述句）
- 若要抽「N 掺杂使带隙变窄」这一本体断言 → `evidence_class: inferred`，
  且 `note` 写「证据为本文转述，原始证据在文献 [5]，本案例未提供该文献全文」。

## 5 最小充分证据的正确边界

- 断言：`A7: At 10 mg/kg daily, compound 7 reduced tumor volume by 42% in
  high-fat-diet mice compared with vehicle.`
- ❌ 过短：`snippet: "compound 7 reduced tumor volume by 42%"`（丢剂量/对照/模型）
- ❌ 过长：整段 6 句（含机制讨论）
- ✅：
  ```
  "In mice fed a high-fat diet, compound 7 (10 mg/kg, daily) reduced tumor
   volume by 42% compared with vehicle (p < 0.01, n = 12)."
  ```
  `source_location: "§Results ¶3, sentences 2"`, `char_span: [2281,2409]`
- 判据：单独看这个片段，第三方能判 A7 真假；删任一分句就不成立。

## 6 比较型断言

- 原文：`The apparent rate constant was 0.041 min-1, 2.6 times that of the
  undoped sample.`
- ✅ `A8: The N-doped sample had a 2.6-fold higher apparent rate constant than
  the undoped sample.`（`predicate: outperforms`, `qualifier: "2.6x"`, `direct`）
- 可选第二条：`A9: The apparent rate constant of the N-doped sample was
  0.041 min-1.`（`qualifier: "0.041 min-1"`, `direct`）
- 两条都能独立判真假 → 都合法；若只保留一条，保留比较型（信息量大）。

## 7 阴性结果必须抽

- 原文：`No significant difference in viability was observed between the two
  groups (p = 0.62).`
- ✅ `A10: There was no significant difference in cell viability between the
  two groups.`（`predicate: no_difference`, `polarity: negative`,
  `qualifier: "p = 0.62"`, `direct`）
- ❌ 漏抽（只抽阳性结果）→ 会被判「完整」不足。

## 8 主体还原（代词）

- 原文：`It significantly reduced tumor volume in mice.`（前句主语 `compound 7`）
- ✅ `A11: Compound 7 significantly reduced tumor volume in mice.`
- 若前文主体不明（`it` 指代不清）→ **不抽**，`uncertainties` 记
  「§X ¶Y 主语 `it` 指代不清，无法还原主体，未抽断言」。

## 9 溯源链完整写法

```json
{
  "assertion_id": "A2",
  "text": "Compound 7 reduced tumor volume by 42% in high-fat-diet mice at 10 mg/kg daily.",
  "subject": "compound 7", "predicate": "decreases", "object": "tumor volume",
  "qualifier": "42%, 10 mg/kg daily", "conditions": ["high-fat-diet mice", "vehicle control"],
  "polarity": "positive", "evidence_class": "direct",
  "evidence_ids": ["E2"], "source_section": "results"
}
```
```json
{
  "evidence_id": "E2",
  "snippet": "In mice fed a high-fat diet, compound 7 (10 mg/kg, daily) reduced tumor volume by 42% compared with vehicle (p < 0.01, n = 12).",
  "source_location": "JATS p-014",
  "char_span": [2281, 2409],
  "supports_assertion_ids": ["A2"],
  "language": "en", "note": ""
}
```
```json
{"paper_id": "10.1000/example.2024.001", "title": "<合成示例标题>",
 "authors": ["Doe J", "Roe R"], "year": 2024, "venue": "Example Journal",
 "version": "published", "source_url": null, "license": null,
 "retrieved_from": "/input/case.json"}
```
回溯路径：`A2 → E2 (JATS p-014) → source.paper_id → authors/year/version`，
任一步缺失即 `provenance_complete: fail`。

## 10 反例：整段塞进一个字段（最常见失分）

- ❌
```json
{"assertion_id": "A1",
 "text": "The N-doped sample degraded 92% within 60 min and the undoped sample
          degraded 48%, which suggests doping improves activity, and the rate
          constant was 2.6 times higher, although stability remains an issue.",
 "evidence_ids": ["E1"]}
```
问题：4 个独立命题挤在一条；含 `which suggests`（推断）与 `although`（让步）；
不可独立判真假。**必须拆成 4–5 条**。
- ✅ 拆成：92%（direct）/ 48%（direct）/ 2.6 倍（direct）/
  「掺杂改善活性」（inferred）/「稳定性是限制」（inferred 或 direct，视原文）。

## 使用提示

示例只示范**拆解逻辑与字段写法**。正式运行时，`text` 必须是**当前案例原文
真实陈述的断言**，`snippet` 必须是**当前案例的真实原文片段**。
示例中的数字、DOI、作者**不得**出现在交付的 `result.json` 中。
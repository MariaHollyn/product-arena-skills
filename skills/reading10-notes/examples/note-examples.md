# 例程写法对照（示例 / illustrative）

> **本文件为格式与方法示意，材料为自拟合成论文片段（光催化方向），不是任何真实案例的
> 答案，也不含任何真实论文内容。** 正式评测案例由平台提供。

演示四件事：卡片字段怎么填、节摘要怎么写、原子条目怎么拆、三桶怎么分。

---

## 一、论文卡片（合格样例）

**材料**：自拟 9 页双栏论文片段，标题
`Visible-Light Photocatalytic Degradation of Methylene Blue over N-Doped TiO2`。

```json
"paper_card": {
  "title": "Visible-Light Photocatalytic Degradation of Methylene Blue over N-Doped TiO2",
  "authors": ["A. Author", "B. Author"],
  "year": 2024,
  "venue": "J. Catal.",
  "research_question": "考察 N 掺杂 TiO2 在可见光（lambda > 420 nm）下对亚甲基蓝的降解活性，并检验掺杂是否相较比表面积主导该活性。",
  "data": {"source": "实验室合成（溶胶-凝胶法）与商业 P25 对照",
           "n": "4 组样品 × 3 次独立实验",
           "range": "染料初始浓度 10–50 mg/L", "type": "光谱表征与降解动力学数据"},
  "method": {"name": "可见光光催化降解实验 + UV-Vis / XRD 表征",
             "conditions": ["catalyst 50 mg", "MB 100 mL at 10 mg/L (范围 10–50 mg/L)",
                            "lambda > 420 nm (300 W Xe lamp, 420 nm cutoff)",
                            "25 °C", "dark stirring 30 min", "n = 3"]},
  "main_findings": [
    "N 掺杂样品在可见光 60 min 内降解 92% 的 MB，未掺杂样品仅 21%。",
    "掺杂样品带隙 2.85 eV，窄于未掺杂的 3.15 eV。",
    "初始染料浓度由 10 升至 50 mg/L 时，表观速率常数由 0.021 降至 0.004 min-1。"
  ],
  "contribution": "作者声称掺杂（而非比表面积）主导可见光活性。",
  "limitations": [
    {"text": "作者指出未考察长期循环稳定性。", "provenance": "author_stated", "anchor": "p9¶2"},
    {"text": "仅在单一 pH（7）下测试，未覆盖酸碱范围。", "provenance": "inferred", "anchor": "p4¶3"}
  ],
  "keywords": ["photocatalysis", "N-doped TiO2", "visible light", "methylene blue"]
}
```

**合格处**：`method.conditions` 六项均含数值/单位/因子；`main_findings` 三条都带
方向+数值+条件；`limitations` 区分 `author_stated` 与 `inferred`。

**不合格反例**：
```json
"method": {"name": "光催化实验", "conditions": ["可见光", "室温"]}
"main_findings": ["掺杂提高了催化活性"]
"limitations": [{"text": "样本量小"}, {"text": "未做长期稳定性"}]
```
问题：conditions 无数值（不可复现/不可比较）；findings 无数值无方向
（不可核验）；limitations 两条都未标来源（把通用批评或推断当作者自述）。

---

## 二、节摘要（合格 vs 不合格）

**合格**（结果节 S3.2，`key_elements: ["result","comparison"]`）：
> 本节比较掺杂与未掺杂样品的可见光降解性能。在 lambda > 420 nm、催化剂 50 mg、
> MB 10 mg/L 条件下，掺杂样品 60 min 内降解 92%，未掺杂对照仅 21%；掺杂样品
> 带隙 2.85 eV，窄于对照的 3.15 eV。该对比为讨论节"掺杂主导活性"的论证提供主证据。

**不合格**：
> 本节研究了光催化降解性能。结果表明掺杂样品性能优异。这为后续研究提供了基础。
> ← 无数值、无方向、无对比、无位置说明；"性能优异"是评价不是结果

---

## 三、原子条目拆分（关键）

**坏条目**（一条塞三个断言 + 因果）：
```json
{"id": "K1", "claim": "掺杂导致活性提高，降解率达 92%，且优于文献报道值",
 "anchor": "p7c1¶2", "verifiable": "machine"}
```
问题：① 三个断言（因果 / 数值 / 跨文献比较）混一条；② 因果与跨文献其实是 `human`；
③ `evidence.quote` 缺失。

**正确拆法**（拆成三条，各归各桶）：

```json
[
 {"id": "K0008",
  "claim": "N 掺杂样品在可见光 60 min 内降解 92% 的亚甲基蓝，未掺杂样品为 21%",
  "kind": "finding", "section_id": "S3.2", "anchor": "p7c1¶2",
  "evidence": {"quote": "the doped sample reached 92% degradation whereas the undoped sample reached only 21%",
               "figure_or_table": "Fig. 3b"},
  "verifiable": "machine", "confidence": "high",
  "conditions": ["lambda > 420 nm", "60 min", "50 mg catalyst", "10 mg/L MB"],
  "tags": ["photocatalysis", "doping"]},

 {"id": "K0009",
  "claim": "掺杂样品带隙 2.85 eV，窄于未掺杂的 3.15 eV",
  "kind": "finding", "section_id": "S3.1", "anchor": "p6c2¶2",
  "evidence": {"quote": "the estimated band gap of the doped sample, 2.85 eV, is narrower than that of the undoped sample (3.15 eV)",
               "figure_or_table": "Fig. 2"},
  "verifiable": "machine", "confidence": "high",
  "conditions": [], "tags": ["bandgap", "doping"]},

 {"id": "K0010",
  "claim": "作者将活性提升归因于掺杂（而非比表面积），依据是掺杂后带隙变窄",
  "kind": "finding", "section_id": "S4.1", "anchor": "p8c1¶1",
  "evidence": {"quote": "This suggests that doping, rather than surface area, dominates the activity",
               "figure_or_table": "-"},
  "verifiable": "human", "confidence": "medium",
  "conditions": [], "tags": ["mechanism", "doping"]}
]
```

对应拆分记录：
```json
"verification_split": {
 "machine": [
   {"ref": "K0008", "check": "numbers", "how": "对照 p7c1¶2 原文 'reached 92%' 与 'only 21%'"},
   {"ref": "K0009", "check": "numbers", "how": "对照 p6c2¶2 原文 '2.85 eV' 与 '3.15 eV'"}
 ],
 "human": [
   {"ref": "K0010", "check": "causal_attribution",
    "why": "作者仅给出'掺杂而非比表面积'的相关性推断，未设比表面积梯度对照实验，数据不足以判定因果"}
 ],
 "unverified": []
}
```

**注意**：K0010 的 `claim` 特意写成"作者将……归因于……"，而不是"掺杂主导活性"。
**归因是作者的判断，不是可核验的事实**——措辞必须把判断挂在作者名下。

---

## 四、`evidence.quote` 正反例

| 写法 | 判定 | 问题 |
|---|---|---|
| `"the doped sample reached 92% degradation"` | 合格 | 逐字、短、足以支撑数值断言 |
| `"...increased...reached 92%..."` | 不合格 | 省略号拼接不相邻句，掩盖上下文 |
| `"掺杂样品降解率达 92%"` | 不合格 | 是译文不是原文逐字；除非材料本身是中文 |
| `"该实验表明掺杂显著提升活性"` | 不合格 | 是转述/结论，不是原文片段 |
| `"did not improve stability"` 用于支撑"稳定性提高" | 不合格 | 引文与断言方向相反（最严重的错法） |

---

## 五、章节地图样例

```json
"section_summaries": [
 {"section_id": "S1", "title": "1. Introduction", "anchor": "p1–p2", "order": 1,
  "summary": "…", "key_elements": ["question", "comparison"],
  "figures_tables": [], "confidence": "high"},
 {"section_id": "S2.1", "title": "2.1 Sample preparation", "anchor": "p3", "order": 2,
  "summary": "…", "key_elements": ["method", "data"],
  "figures_tables": [], "confidence": "high"},
 {"section_id": "S2.2", "title": "2.2 Characterization", "anchor": "p3–p4", "order": 3,
  "summary": "…", "key_elements": ["method"],
  "figures_tables": ["Fig. 1"], "confidence": "high"},
 {"section_id": "S3.1", "title": "3.1 Band gap analysis", "anchor": "p6", "order": 4,
  "summary": "…", "key_elements": ["result", "comparison"],
  "figures_tables": ["Fig. 2"], "confidence": "high"},
 {"section_id": "S3.2", "title": "3.2 Photocatalytic activity", "anchor": "p7", "order": 5,
  "summary": "…", "key_elements": ["result", "comparison"],
  "figures_tables": ["Fig. 3", "Table 1"], "confidence": "high"}
]
```

注意：`order` 连续；`section_id` 照原文编号；子节各成一条（`S2.1`、`S2.2` 分开）；
`Reviewer`、`Acknowledgements`、`References` 不入表。

---

## 六、常见的"看起来对但其实错"清单

| 写法 | 为什么错 | 改法 |
|---|---|---|
| `claim: "掺杂显著提升活性"` 配 `verifiable: "machine"` | 无统计检验值，"显著"是修辞，不可机验 | 改成带数值的表述或归 `human` |
| `claim: "A 导致 B"` 引文是 `associated with` | 相关被写成因果，结论被加强 | 改 claim 为"与……相关"，归 `machine` 或 `human` |
| `limitations` 三条全无 `provenance` | 无法区分作者自述与推断 | 每条标 `author_stated`/`inferred` |
| `main_findings` 写"本文具有重要意义" | 是评价，不是发现 | 删掉，或移到 `uncertainties` 并标为作者声称 |
| 节摘要写成第一段复述 | 摘要 ≠ 抄段；且丢了数值/位置 | 用"做了什么→得到什么→在论证中的位置"三段式 |
| 卡片 `method.conditions: []` | 无条件 = 不可复现、不可比较 | 至少温度/浓度/n/时间/体系 |
| 图内趋势写在 summary 里但图读不出 | 臆测图内容 | 只记图号；相关内容标 `unverified` |
| `verification_split.human: []` | 真实论文必有判断性断言 | 找出机制/外推/重要性声称条目 |
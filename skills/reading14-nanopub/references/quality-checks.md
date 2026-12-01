# 7 项质量检查

每项检查给 `pass` / `fail` / `not_applicable` + **具体 `basis`**。
`basis` 必须能让第三人复核，不能写「已检查」「无明显问题」。

## 1 `atomicity`（原子性）

**查什么**：断言是否单一命题、可独立判真假、无代词。

| fail 模式 | 例 | 修法 |
|---|---|---|
| 并列双命题 | `X increased Y and Z decreased W.` | 拆 2 条 |
| 转折双命题 | `X worked in vitro, but failed in vivo.` | 拆 2 条 |
| 含代词 | `It reduced inflammation.` | 还原主体 |
| 不可判 | `The results were promising.` | 改为具体结果或删除 |
| 过度碎片 | `Y increased by 1%.` + `Y increased by 2%.`（同一命题） | 合并 |

`basis` 示例：`"A5 含 `and` 连接两个独立结果（Ra 下降 / Rq 下降），已拆为 A5、A6。"`

## 2 `scope_preserved`（范围守恒）

**查什么**：条件、人群、剂量、体系、时间窗、对照是否丢失或被扩大。

| fail 模式 | 例 | 修法 |
|---|---|---|
| 丢体系 | 原文 `in vitro`，断言未写 | 补 `conditions` |
| 丢剂量 | 原文 `at 10 mg/L`，断言只写「抑制了生长」 | 补 `qualifier` |
| 丢对照 | 原文 `versus placebo`，断言写「降低了 X」 | 补 `conditions` |
| 范围扩大 | 原文 `in mice` → 断言 `in mammals` | 收回到原文范围 |
| 人群泛化 | 原文 `adults 18-65` → 断言「对人有效」 | 收回到原文人群 |
| 时间泛化 | 原文 `within 60 min` → 断言「可快速降解」 | 补时间窗 |

`basis` 示例：`"A3 原文限 `in vitro (HepG2 cells)`，断言 conditions 已含该体系，范围未扩大。"`

## 3 `evidence_sufficient`（证据充分）

**查什么**：`snippet` 是否真的支撑该断言（同方向、同强度、同条件）。

| fail 模式 | 例 | 修法 |
|---|---|---|
| 方向相反 | 原文「无显著差异」，断言「显著提高」 | 改断言或换证据 |
| 强度更高 | 原文「相关」，断言「导致」 | 降 predicate 或降为 inferred + 标注 |
| 条件不同 | 原文「高剂量组」，断言未限定 | 补条件 |
| 证据是转述 | 原文「Smith 等报道 X」，断言「X 成立」 | 改抽「Smith 等报道 X」 |
| 证据无关 | snippet 主题相近但结论不同 | 换证据或删断言 |

`basis` 示例：`"A7 断言『X 抑制 Y』，E9 snippet 为『X showed no effect on Y (p=0.62)』，方向相反。"`

## 4 `evidence_minimal`（证据最小）

**查什么**：是否整段搬运、是否超长、是否夹带无关内容。

判据：`snippet` 长度 > 该断言所需；或删除其中任一分句后仍能支撑 → 不最小。

| fail 模式 | 修法 |
|---|---|
| 整段（>3 句）复制 | 截到承载条件与结论的 1–2 句 |
| 含下一句无关内容 | 截断到断言落点 |
| 含整张表格 | 只留标题 + 相关行 |
| 同一 snippet 支撑 5 条不相关断言 | 拆 snippet 或复核断言是否真被支撑 |

`basis` 示例：`"E4 含 5 句，其中第 3-5 句讨论机制，与 A4（降解率）无关，已截断为前 2 句。"`

## 5 `relation_correct`（关系类型正确）

**查什么**：因果 / 相关 / 共现 / 比较 是否被升级或错置。

| 原文 | 允许 predicate | 禁止 predicate |
|---|---|---|
| `was associated with` | `associated_with` | `causes` / `leads_to` |
| `correlated with` | `correlated_with` | `causes` |
| `resulted in` / `led to` | `causes` | — |
| 时序「先 X 后 Y」 | `precedes` 或 `associated_with` | `causes` |
| 共现「两者都升高」 | 各一条 `increases` | 任何 X→Y 关系 |
| `X outperformed Y` | `outperforms` | `causes` |

`basis` 示例：`"A6 predicate=causes，但 E6 原文为 `was associated with`，属相关升级为因果，已改 predicate 为 associated_with。"`

## 6 `subject_correct`（主体正确）

**查什么**：主体是否被还原、是否错置（尤其代词与综述转述）。

| fail 模式 | 修法 |
|---|---|
| 代词未还原 | 换成原文实际对象 |
| 主体错置（把被引文献的作者当本文作者） | 改为「Smith et al. reported ...」 |
| 主体过宽（把子群体结论套到全体） | 收窄到原文主体 |
| 主体缺失（被动句无施事） | 补施事或改为过程陈述 |

`basis` 示例：`"A2 原文主语为 `it`，前句指代 `N-doped TiO2`，已还原；A9 原文为转述 [5]，断言主体已改为 `previous studies`。"`

## 7 `provenance_complete`（溯源完整）

**查什么**：`assertion → evidence → source → paper_id/authors/year/version` 链是否完整。

| fail 模式 | 修法 |
|---|---|
| `evidence_ids` 为空 | 补证据或删断言 |
| `source_location` 不可定位 | 改用输入现成定位体系 |
| `source.paper_id` 为 null 且输入有 DOI | 回填 |
| 多材料案例根元数据套用第一篇 | 每篇独立 `source` |
| `version` 写 `unknown` 但输入给了 | 回填 |
| 断言无法沿链回到原文 | 删或标 `uncertainties` |

`basis` 示例：`"全部 12 条断言均可经 evidence.source_location 定位到 §Results/§Discussion 段落，source.paper_id = 输入 DOI。"`

## 8 整体 `summary` 写法

```
"12 条断言 / 13 条证据；7 项检查：atomicity pass、scope_preserved pass、
evidence_sufficient pass、evidence_minimal 1 处 fail（E7 含 4 句，已截断）、
relation_correct 1 处 fail（A9 相关被写成因果，已改）、subject_correct pass、
provenance_complete pass。剩余不确定 2 条见 uncertainties。"
```

## 9 记录写法（`checks` 数组）

```json
[{"check":"atomicity","result":"pass","basis":"12 条断言均为单一命题，无并列/转折/代词。","assertion_ids":["A1","A2"]},
 {"check":"relation_correct","result":"fail","basis":"A9 predicate 原为 causes，原文为 associated with，已改。","assertion_ids":["A9"]},
 {"check":"evidence_minimal","result":"fail","basis":"E7 原含 4 句，已截断至承载条件的 2 句。","assertion_ids":["A7"]}]
```

**关键纪律**：`fail` 记录的价值在于**暴露问题**，涂成 pass 会让整个质量报告失效。
已修的问题保留 `fail` 并在 `basis` 写「已改」，比改成 pass 更可核验。

## 10 `not_applicable` 何时用

- 案例只有 1 条断言 → `atomicity` 可 `pass`，但 `evidence_minimal` 若唯一片段
  无法判断最小性可 `not_applicable`（并说明理由）。
- 原文为纯理论推导、无实验条件 → `scope_preserved` 可 `not_applicable`。
- **不得**因为「懒得查」用 `not_applicable`；每个 `not_applicable` 都要写理由。
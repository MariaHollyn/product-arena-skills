---
name: structured-paper-notes
description: >
  Turn a real research paper into reusable structured notes: one summary per
  original section in the paper's own order, a fixed-field paper card
  (question/data/method conditions/main findings/limitations), and atomic
  knowledge items, each anchored to section / paragraph / page / figure.
  Splits every assertion into machine-checkable (quote-backed) and
  human-confirm (judgment) so notes stay searchable, comparable and auditable.
  Use for literature notes, structured abstracts, reading cards, evidence
  tables, or paper screening. Do NOT use for full translation, verbatim
  reproduction, or scoring the paper's quality.
license: MIT
version: 1.0.0
---

# 文献总结与结构化笔记

把论文读成**可复用、可检索、可比较、可审计**的结构化笔记：按论文**自己的章节顺序**
组织，卡片字段固定，每条结论都能指回原文的节/段/页/图，并把
"机器能验的"与"要人来判断的"分开。

四条纪律：**随原文结构**（不自创章节、不打乱顺序）·**锚点必附**（无锚点=不可核验）·
**字段固定**（同一领域跨论文可比）·**证据分级**（引文可查 / 判断需人确认）。

> 本 Skill 是流程规范，不替你读论文。笔记由你按字段逐节产出；
> `src/selfcheck.py` 只在交付前做结构自检，不生成任何笔记内容。

## 预算纪律（先读这条）

评测预算：**900 秒、64 次模型请求、每次响应 16384 tokens**（含推理）。三个案例各跑三次。

- **主产物优先**：`section_summaries` + `paper_card` 是骨架，必须先写完；`knowledge_items`
  与 `uncertainties` 次之。宁可 items 少而准，不要卡片残缺。
- **一遍通读 + 一遍落笔**：先通读建立章节地图与证据位置，再逐节一次性写；
  不要反复回读同一节。回读一次的成本 ≈ 多写两节。
- **不建流水线**：不要另写抽取脚本、不要逐段生成中间稿、不要为"总结"先全文翻译。
- **只写材料里有的**：不要为该论文补领域背景、不要替作者推断未写的结论、
  不要"顺手"评论文献重要性。省下的预算用来把判断与证据对应准确。
- **超长论文分批落盘**：按章节分批把已完成的 `section_summaries` 写入
  `/app/output/result.json`（`status=partial`），再继续。**超时 = 未完成**，比 partial 更重。

## 何时使用 / 不用

**用**：读论文做结构化笔记 / 文献卡片 / 证据表 / 阅读报告；要求"按原文结构总结、
可检索可比较"；要求"结论有出处、限制讲清楚"；论文筛选与综述素材整理。

**不用**：整篇翻译（用双语翻译类 Skill）；只问一个具体问题的问答；
需要复述原文大段文字（本 Skill 只产**摘要 + 原子结论**，不复述）；
评价论文质量好坏（本 Skill 记录作者自述的局限，不做质量打分）。

**易混**：`task.md` 的 `output_contract` 里有 `section_summaries` / `paper_card` /
`knowledge_items` 才是本任务；只有段落双语数组的是翻译任务。

## 流程

### 第 0 步 · 读材料与字段适配

1. 读 `/input/task.md`：确认语言、详略要求、是否需要指定章节、是否要给比较用标签。
2. 读 `/input/case.json`：取 `case_id` 与 `output_contract`。材料字段名不固定，
   依次试 `paper` / `paper_pdf` / `pdf` / `path` / `text` / `source_text` /
   `content` / `sections` / `files`。
3. **有 PDF 就读真实 PDF**：按页取文本、还原**双栏阅读顺序**、分清正文/脚注/
   图表标题/页眉页脚；图表看编号与标题文字，不臆测图里画了什么。
4. **字段适配**：`output_contract` 声明的键**必须全部出现**。本文角色名仅作内部约定，
   实际以 `output_contract` 键名为准：

| 角色 | `output_contract` 里可能出现的键名 |
|---|---|
| 章节摘要数组 | `section_summaries` / `sections` / `summaries` / `outline` |
| 论文卡片 | `paper_card` / `card` / `metadata` / `profile` |
| 知识条目 | `knowledge_items` / `items` / `notes` / `findings` / `claims` |
| 机器可验 / 人确认拆分 | `verification_split` / `checks` / `machine_vs_human` / `evidence` |
| 不确定项 | `uncertainties` / `open_questions` / `flags` |

`case_id` 原样回填；`status` 取 `success` / `partial` / `unable`。

### 第 1 步 · 建章节地图（**先做，它决定结构分与检索性**）

通读一遍，用论文**自己的**章节标题建地图。不合并、不重排、不自创"研究背景/方法/
结果/讨论"四段式覆盖原文结构——原文有 `2.1`、`2.2` 就照记。

| 层级 | `section_id` | `title` | `anchor` |
|---|---|---|---|
| 一级 | `S1` | `1. Introduction` | `p1` |
| 二级 | `S1.2` | `2.1 Materials` | `p3` |
| 三级 | `S1.2.1` | `2.1.3 Characterization` | `p5` |

规则：

- **标题照抄**（原文语言，可加译文于 `title_translated`）；编号不重排、不改写。
- **层级不虚增**：原文只有两级就记两级；没有编号的段落归入其所属章节，不造 `S0`。
- **顺序即原文顺序**：`section_summaries` 的顺序 = 论文阅读顺序。跨页章节锚点写
  `p6–p8`（起始页–结束页）。
- **图表位置入地图**：见 `references/anchoring-map.md`，图/表登记到其**所在章节**，
  这是知识条目锚图锚表的前提。

### 第 2 步 · 建论文卡片（固定字段，**跨论文可比靠它**）

按 `references/paper-card.md` 的固定字段填。**字段是固定的，值必须来自原文**：

| 字段 | 填什么 | 不许填 |
|---|---|---|
| `research_question` | 原文明确提出的问题/目标（引作者措辞） | 你替作者总结的更"深刻"的问题 |
| `data` | 数据来源、样本量、时间范围、地点、数据类型 | 泛泛的"实验数据" |
| `method` | 方法名称 + **关键条件**（温度/浓度/n/采样/仪器型号/软件版本/统计检验） | 只有方法名而无限定 |
| `main_findings` | 作者明确陈述的主要发现（2–5 条，带数值与方向） | 你的解读、该领域的意义 |
| `limitations` | **作者自述的**局限 + 明确标注 `[inferred]` 的可推断局限 | 把可推断项说成作者自述 |
| `contribution` | 作者声称的贡献（一句） | 论文的"重要性"评价 |

**铁律**：`limitations` 必须区分 `author_stated` 与 `inferred`；`inferred` 项一律
进 `uncertainties` 并 `needs_human: true`。原文没写"局限"章节时，`limitations` 填
`[]` + `note: "原文未设局限章节"`，**不许**自己编三条。

### 第 3 步 · 逐节摘要（按原文顺序，一节一条）

每条 `section_summaries` 必须齐备：

```
section_id · title · anchor(page) · summary(3–6 句) · key_elements[]
                                            · figures_tables[] · notes
```

`summary` 写法：**先"这节做了什么/说了什么"，再"得到什么"，最后"与全文论证的关系"**。
不逐句复述；不引入后文信息（后文结论只在其所属节出现）。

`key_elements[]` 是**该节承载的研究要素**，取值来自固定枚举：

| 枚举 | 含义 | 不该出现在哪 |
|---|---|---|
| `question` | 问题/假设/目标 | 方法节通常没有 |
| `data` | 数据/样本/材料 | 讨论节通常没有 |
| `method` | 方法/条件/仪器/模型 | — |
| `result` | 结果（含数值方向） | 引言通常没有 |
| `interpretation` | 作者解释/机制假设 | — |
| `comparison` | 与既有文献/对照组的比较 | — |
| `limitation` | 局限/边界条件 | 结果节通常没有 |
| `conclusion` | 该节小结论 | — |

**结果节的数值必须进 `summary` 或 `key_figures`**：方向 + 量级 + 条件三件套。
只写"显著提高"而不写提高多少、在什么条件下 → 该条 `confidence=low`。

### 第 4 步 · 原子知识条目（**检索与比较的真正单位**）

一条 item = 一个可独立检索、可独立核对、可独立引用的**单一断言**。不复述整段，
不把三条结论塞一条。

```json
{"id": "K0007",
 "claim": "一句话断言（含方向与条件，不含'作者认为'式模糊）",
 "kind": "finding|method|data|limitation|comparison|definition",
 "section_id": "S1.3",
 "anchor": "p7c1¶2",
 "evidence": {"quote": "支撑该断言的原文片段（逐字，≤60 词）",
              "figure_or_table": "Fig. 3b / Table 2 / -"},
 "verifiable": "machine|human",
 "confidence": "high|medium|low",
 "conditions": ["at 25 °C", "n = 3", "pH 7"],
 "tags": ["photocatalysis", "doping"]}
```

规则：

- **一断言一条**：含 `and` 连接的两个独立结论 → 拆两条。
- **`evidence.quote` 逐字**：能直接对回原文；拼不出引文 = 这条不可核验，不要写。
- **必带条件**：`claim` 与 `conditions` 都不能丢限定（浓度/温度/n/时间/体系）。
- **`verifiable` 判定**见 `references/verification-split.md`：数值、条件、引文、
  图号可机验 → `machine`；机制解释、因果归属、"首次/重要"式判断 → `human`。
- **禁止**：把作者相关关系写成因果；把 `may` 写成 `does`；把"本文中最优"写成"被证明最优"；
  合并不同实验条件的结果。

### 第 5 步 · 机器可验 / 人确认拆分（**可审计性的核心**）

对全部 items 与 card 字段做一次拆分（判据见 `references/verification-split.md`）：

```json
"verification_split": {
  "machine": [{"ref": "K0007", "check": "numbers/units", "how": "对照 p7c1¶2 原文 92% 与 60 min"}],
  "human":   [{"ref": "K0009", "check": "causal_attribution", "why": "作者仅相关，未做因果实验"}],
  "unverified": [{"ref": "K0011", "reason": "该条来自摘要，正文未见对应数据"}]
}
```

- `machine` 项必须能被第三人在原文中**用字符串/数值比对**验证。
- `human` 项必须写清**为什么机器验不了**（因果、外推、价值判断、跨文献比较）。
- `unverified` 是诚实项：摘要与正文不一致、图表内数据无法读出、某结论正文没有支撑。
  **宁可进 `unverified`，不要伪装成 machine。**

### 第 6 步 · 产出与自查

写 `/app/output/result.json`，顺序：`status` / `status_reason` → `paper_card` →
`section_summaries` → `knowledge_items` → `verification_split` → `uncertainties`。
余量够就跑一次 `python3 src/selfcheck.py /app/output/result.json`（只验结构）。

自查见文末清单。

## 输出契约

```json
{
  "case_id": "<原样回填；无则 unknown>",
  "status": "<success|partial|unable>",
  "status_reason": "<partial/unable 必填：读到哪节、缺什么、为何>",
  "language": "<zh|en|...>",
  "paper_card": {
    "title": "<照抄原文标题>",
    "authors": ["<原文作者>"],
    "year": "<原文年份；无则 null>",
    "venue": "<期刊/会议；无则 null>",
    "research_question": "<作者明确提出的问题>",
    "data": {"source": "<来源>", "n": "<样本量>", "range": "<时间/空间范围>",
             "type": "<数据类型>"},
    "method": {"name": "<方法>", "conditions": ["<关键条件，含数值与单位>"]},
    "main_findings": ["<发现 1（含数值与方向）>", "<发现 2>"],
    "contribution": "<作者声称的贡献>",
    "limitations": [
      {"text": "<局限>", "provenance": "author_stated|inferred", "anchor": "<p10¶3>"}
    ],
    "keywords": ["<原文关键词>"]
  },
  "section_summaries": [
    {"section_id": "S1.2", "title": "<原文标题照抄>", "title_translated": "<可省>",
     "anchor": "<p3–p5>", "order": 2,
     "summary": "<3–6 句>",
     "key_elements": ["method", "result"],
     "figures_tables": ["Fig. 1", "Table 1"],
     "key_figures": [{"value": "92%", "condition": "60 min, visible light"}],
     "confidence": "high|medium|low"}
  ],
  "knowledge_items": [
    {"id": "K0001", "claim": "<单断言>", "kind": "<finding|method|data|limitation|comparison|definition>",
     "section_id": "S1.2", "anchor": "<p4c1¶2>",
     "evidence": {"quote": "<逐字原文片段>", "figure_or_table": "<Fig. 1 | Table 2 | ->"},
     "verifiable": "machine|human", "confidence": "high|medium|low",
     "conditions": ["<条件>"], "tags": ["<标签>"]}
  ],
  "verification_split": {"machine": [], "human": [], "unverified": []},
  "uncertainties": [
    {"location": "<p6¶2 或 K0009>", "issue": "<哪里不确定>",
     "handling": "<如何处置>", "needs_human": true}
  ],
  "coverage": {"sections_total": 0, "sections_summarized": 0,
               "missing_sections": [], "pages_read": "<p1–p12>"}
}
```

**硬性要求**：

- `section_summaries` 按原文顺序，覆盖全部有实质内容的章节；`coverage` 自洽。
- 每条 summary 有 `anchor`（页码或节页范围）与 `key_elements`。
- `paper_card` 字段齐；`method.conditions` 非空且含数值/单位；`limitations` 区分来源。
- 每条 item 有 `claim` / `anchor` / `evidence.quote`（逐字）/ `verifiable` / `conditions`。
- `verification_split` 三桶都在；每条 item 恰好归入一桶（machine / human / unverified）。
- 一切以真实材料为准；**不补造数据、不虚构图表内容、不假装读到未读章节**。

## 降级与异常

按此顺序牺牲，**每一步写进 `status_reason`**：

1. 先保 `paper_card` 完整（问题/数据/方法/发现/局限五要素），它是最高价值产物。
2. 再保 `section_summaries` 覆盖主要章节；可丢掉非核心章节（致谢/附录）。
3. `knowledge_items` 可以只覆盖结果节与结论节，但每条必须带 `evidence.quote`。
4. `verification_split` 可以只写已归桶的 item，未归桶的进 `unverified`。
5. 材料确实读不出才 `status=unable`。

| 情况 | 处置 |
|---|---|
| 扫描件无文本层 | `status=partial`；只记录可辨识的卡片字段，图表内容标 `unverified`，不臆测 |
| 无原文局限章节 | `limitations=[]` + `note`；可推断项另列 `inferred` 但必须入 `uncertainties` |
| 摘要与正文数值不一致 | 两者都记，正文为准，差异入 `uncertainties` 与 `unverified` |
| 图表数据读不出 | `figure_or_table` 记编号，`key_figures` 留空，该 item `confidence=low` |
| 章节无编号 | 按 `title` 顺序编号 `S1, S2…`，`notes` 声明"原文无编号，按出现顺序编号" |
| 论文过长只读了部分 | `coverage.missing_sections` 写清，`status=partial` |
| 方法是多种组合（2×3 设计） | `method.conditions` 列全因子与水平，不要只写一种 |
| 作者措辞过强（"novel/first"） | 可照录于 `contribution`（标 `author_stated`），但 `claim` 中不得替作者强化 |
| 无法判断某条是因果还是相关 | `verifiable=human`，`claim` 用中性措辞，入 `uncertainties` |
| 相关领域背景不足 | 只记录原文所有，不补背景；`uncertainties` 记"术语需领域确认" |

## 自查清单（交付前逐项确认）

- [ ] `result.json` 存在，`output_contract` 声明的键全部出现，`case_id` 已回填
- [ ] `paper_card` 五要素齐（question/data/method/findings/limitations），
      `method.conditions` 含数值与单位
- [ ] `limitations` 每条区分 `author_stated` / `inferred`，`inferred` 已入 `uncertainties`
- [ ] `section_summaries` 顺序 = 原文顺序，覆盖主要章节，`coverage` 自洽
- [ ] 每条 summary 有 `anchor` + `key_elements`，结果节含方向+量级+条件
- [ ] 每条 item 是**单一断言**，有 `anchor` 与**逐字** `evidence.quote`
- [ ] item 的 `conditions` 未丢限定（温度/浓度/n/时间/体系）
- [ ] `verification_split` 三桶齐，每条 item 恰好归入一桶
- [ ] 相关未被写成因果；`may` 未被写成 `does`；"本文最优"未被写成"被证明最优"
- [ ] 图/表编号与原文一致，未读出的图表已标 `unverified`
- [ ] 无补造数据、无虚构图表内容、无假装读到未读章节

## 判定优先级

1. **有出处**：无锚点无引文的断言，价值为零（宁可少写，不可裸写）
2. **不歪曲**：相关/因果、情态强度、条件限定，一律按原文
3. **结构忠实**：按原文节序，不自创章节
4. **可比较**：卡片字段固定，条件写全，跨论文才可比
5. **可读性**：语言简洁专业，最后才考虑

**宁可少一条 item，不可多一条无引文的 item。**

## 资源

`SKILL.md`（本文件）· `references/` 四份规则：

- `references/paper-card.md` — 卡片固定字段、取值来源、`author_stated`/`inferred` 判定
- `references/section-map.md` — 章节地图、编号规则、`key_elements` 枚举与图表归属
- `references/anchoring-map.md` — 锚点格式（节/段/页/图表）、跨页章节、图表登记
- `references/verification-split.md` — machine/human/unverified 判据、逐类断言归类表

`examples/minimal-run/` 合成最小示例（标注为示意，非真实案例）·
`src/selfcheck.py` 结构自检（纯标准库，只验形状不生成内容）·
`results/skill_manifest.json` 资源清单。

依赖 Python 3.9+（仅标准库）；PDF 解析用运行环境自带能力，不引入第三方包。
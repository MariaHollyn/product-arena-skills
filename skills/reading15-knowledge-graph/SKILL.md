---
name: literature-kg-builder
description: >
  Build a queryable literature knowledge graph from real paper text: extract only
  entities that actually appear in the paper (researchers, materials, methods,
  tasks, metrics, findings), add evidence-backed typed relations with direction
  and conditions, resolve aliases/abbreviations/casing and same-name conflicts
  without duplicate nodes or wrong merges, and answer at least three real queries
  with result subgraphs that trace back to concrete locations and original
  snippets. Supports incremental update that preserves existing node ids and
  explains new/merged/conflicting relations. Do NOT use to invent entities from
  commonsense, to treat co-occurrence or review paraphrase as direct evidence,
  or to fabricate a graph for papers you cannot read.
license: MIT
version: 1.0.0
---

# 文献知识图谱构建

**一句话**：从真实论文文本抽取**真的出现在文中**的实体与**有证据支撑**的类型化关系，
对齐别名后支持至少 3 个真实查询，且每个节点与边都能回到具体位置与原文片段。

四条纪律：**实体不靠常识补全**、**关系必须有证据与方向**（共现≠因果、转述≠原始）、
**对齐给依据**（宁可不并，不可错并）、**节点边皆可回溯**（位置 + 片段）。

> 本 Skill 是流程规范。实体识别、对齐与关系抽取由你按规则逐条执行；
> `src/selfcheck.py` 只做结构自检，**绝不生成节点、边或查询结果**。

## 预算纪律（先读这条）

评测预算：**900 秒、64 次模型请求、每次响应 16384 tokens（含推理）**。

- **主产物优先**：`nodes` + `edges` + `queries`（≥3 个）是核心。
  任何情况下不许为了补全 `conflicts` / `uncertainties` 而让图谱残缺。
- **两遍成型**：第一遍只做实体锚定（记位置 + 原词，不写长描述）；
  第二遍一次性写出节点、边、对齐记录与查询。**不要反复重写**。
- **规模纪律**：每篇论文通常 **15–40 个节点、15–50 条边**；两篇合计不要
  超过 ~80 节点。**宁可少而精**，不要为凑数把普通名词抽成实体。
- **不要自建流水线**：不要写 NER 脚本、不要跑外部 NLP、不要生成中间文件。
  预算应全部花在读原文与判定关系上。`src/selfcheck.py` 只在余量时跑**一次**。
- 输入过大时按「降级与异常」处理，**不要硬撑到超时**——超时按未完成计。

## 何时使用 / 不用

**用**：从 1–3 篇真实论文构建实体—关系图谱；为已有图谱增量追加论文；
核对实体别名与同名冲突；构造带证据的查询与结果子图；导出可读图谱文件。

**不用**：凭标题/摘要猜测论文内容（读不到正文就不要建图）；写综述；
把领域常识实体（如「人工智能」「气候变化」）塞进图谱；
只要求摘要式总结（用摘要类能力）。

**易混**：用户要的是**可查询、可回溯**的图，不是「知识点罗列」。
没有 `source_location` 与 `snippet` 的节点/边一律不合格。

## 流程（按序执行，不跳步）

### 第 0 步 · 清点材料与边界（最容易出错的地方）

读 `/input/case.json` 与 `/input/task.md`，确认并记录：

1. **论文材料**：可能有 `primary-material.json`（原论文）、
   `secondary-material.json`（新增论文）、`corpus-manifest.json`
   （DOI/作者/来源哈希/许可证）。逐篇独立读取，**每篇建独立的 source 记录**。
2. **元数据归属**：`corpus-manifest.json` 里的根 DOI/title/authors
   **属于第一篇**，**不得套到第二篇**。第二篇用自己的 DOI/作者/年/版本；
   缺失就填 `null` 并进 `uncertainties`。
3. **位置体系**：材料给的是 **JATS 段落 ID**（`p-014`）还是章节号/行号？
   **用现成体系**。本类案例通常**没有 PDF 页码**，
   **不得**把自建序号称作「原 PDF 第 1 页」——这是明确的失分点。
4. **公式与上下标**：行内公式/上下标常被线性化（`TiO2` 而非 TiO₂）；
   照抄线性化文本，`note` 说明「原文为公式/上下标，已线性化」。
5. **不可推断项**：不提供图像像素、补充附件、底层实验/临床数据 →
   **不推断其中数值**；「同篇多种文件格式」不算跨篇证据。
6. **`output_contract`**：以它为准；契约键必须全部出现；`case_id` 原样回填。

`task.md` 是任务说明，**不是论文正文**，不要从它抽实体。

### 第 1 步 · 实体识别（决定「抽得准」）

按 `references/entity-extraction.md` 执行。只抽**论文里真的出现的**六类实体：

| 类型 | `type` | 判据 | 例 |
|---|---|---|---|
| 研究者/团队 | `researcher` | 文中出现的作者、被引作者、课题组 | `<作者姓氏> et al.` |
| 材料/物质 | `material` | 具体物质、样品、化合物、细胞系、数据集对象 | `N-doped TiO2` |
| 方法/技术 | `method` | 具体方法、表征手段、模型、算法 | `XPS`, `sol-gel` |
| 任务/问题 | `task` | 具体研究任务或应用场景 | `dye degradation` |
| 指标/度量 | `metric` | 具体量化指标 | `degradation efficiency` |
| 结论/发现 | `finding` | 论文明确陈述的结论（可作节点） | `N doping narrows band gap` |

每条实体记录：`id`（`N1..Nn`）、`type`、`canonical_name`、`aliases[]`、
`source_anchors[]`（每项含 `paper_id` / `location` / `snippet`）。

**禁止**：
- 抽「常识但文中未出现」的实体（文中没提 `photocatalysis` 就不能抽它当节点）。
- 把普通名词抽成实体（`sample`、`result`、`study`、`figure` 不是实体）。
- 用模型知识补全缩写（文中只说 `P25` 未说「Degussa P25」，就不要扩写）。
- 把综述转述里提到的他人方法，标成**本文使用**的方法（类型相同但关系不同）。

**实体粒度**：`N-doped TiO2` 与 `TiO2` 是两个节点（父子关系用边表达），
不要合并；但 `N doped TiO2` / `N-doped TiO2` / `nitrogen-doped titania`
若是同一对象的不同写法 → 同一节点的 aliases（见第 3 步）。

### 第 2 步 · 关系抽取（决定「连得对」）

只抽**有证据支撑**的关系（判据见 `references/relation-extraction.md`）。
每条边记录：`id`（`E1..En`）、`subject`/`predicate`/`object`、`direction`、
`conditions[]`、`evidence{paper_id, location, snippet, strength}`。

受控 `predicate`（15 个，超出用 `other:<原文动词>`）：

| predicate | 含义 | 方向 |
|---|---|---|
| `uses` | A 使用 B（方法/材料/仪器） | subject→object |
| `produces` | A 生成/合成 B | subject→object |
| `measures` | A 测量 B（方法→指标） | subject→object |
| `improves` | A 提升 B（指标） | subject→object |
| `reduces` | A 降低 B | subject→object |
| `outperforms` | A 优于 B（比较） | subject→object |
| `compares_with` | A 与 B 对比（未判优劣） | 双向 |
| `supports` | A 支撑结论 B | subject→object |
| `contradicts` | A 与 B 相悖 | 双向 |
| `part_of` | A 是 B 的组成部分 | subject→object |
| `applied_to` | 方法 A 用于任务 B | subject→object |
| `requires` | A 依赖条件/材料 B | subject→object |
| `reports` | A（文献/作者）报告 B | subject→object |
| `associated_with` | A 与 B 相关（弱） | 双向 |
| `causes` | A 导致 B（须原文明确因果） | subject→object |

**三层证据强度**（进 `evidence.strength`）：

| strength | 判据 |
|---|---|
| `direct` | 原文明确陈述该关系（同方向、同条件） |
| `inferred` | 需一步推理（如原文给两组数据、未直说「优于」） |
| `contextual` | 只支持「同时出现/同一段落讨论」，**不足以构成该关系** |

`contextual` 的关系**不要建边**——降级为 `uncertainties` 或记为 `undetermined`。
**共现、同段讨论、综述转述、作者推测都不构成 direct 边。**

### 第 3 步 · 实体对齐（决定「对得齐」）

按 `references/alias-resolution.md` 执行。判三级：

| 判定 | 判据 | 动作 |
|---|---|---|
| `merge` | 同一 `paper_id` 内 + 大小写/连字符/空格差异；或文中明示缩写定义 `全称 (缩写)`；或跨篇同 DOI 同名同类型 | 合并，保留 canonical + aliases |
| `uncertain` | 缩写未定义但上下文强烈暗示同一；或中英文名语义对应但无明示 | **不合并**，记录候选对进 `alias_record` 与 `uncertainties` |
| `distinct` | 同缩写指不同对象（跨篇常见）；或同名不同人/不同材料（不同 DOI、不同单位/体系） | 保留两个节点，`alias_record` 记冲突 |

**误并红线**（命中即不得合并）：
1. 跨篇同名但不同 DOI/不同体系（`TiO2` 在两篇里是不同样品）。
2. 缩写同形不同义（`P25` 在一篇是材料、另一篇是页码/样品编号）。
3. 同姓作者不同人（单位或研究主题不同）。
4. 一个是通用类名、一个是具体实例（`doped TiO2` vs `N-doped TiO2`）——
   用 `part_of` 边连接，不合并。
5. 数值型别名（`sample 3` 在两篇是不同样品）。

**合并必须给依据**（`alias_record` 四要素：依据 / 证据锚点 / 置信度 / 保留理由）。

### 第 4 步 · 跨篇对齐与冲突处理

两篇论文常出现「同一实体不同结论」。处置：

- **同实体不同结论** → 两个 `finding` 节点（各自 `paper_id`），之间建
  `contradicts` 边（`strength: direct`，证据两条），**不要**合并成一条结论。
- **同实体不同名称** → 见第 3 步。
- **一篇的方法被另一篇引用** → 建 `reports` 边（引用者 → 被引工作），
  **不要**建成 `uses`（除非原文说「我们采用了该方法」）。
- **根元数据套用** → 禁止（第 0 步第 2 点）。

每条冲突记进 `conflicts[]`（含 `node_ids` / `edge_ids` / 冲突内容 / 处置）。

### 第 5 步 · 来源绑定（决定「回得去」）

每个节点、每条边都必须有证据锚点：

```json
"source_anchors": [{"paper_id": "...", "location": "JATS p-014",
                    "snippet": "<原文片段>", "note": ""}]
```

- **节点锚点**：该实体首次出现或定义处（含缩写定义处）。
- **边锚点**：能支撑该关系的**同方向、同条件**原文片段。
- **位置格式**：`JATS p-014` / `§Results ¶3` / `Table 2, row ...` / `Fig. 3 caption`。
  **不得**自造页码。
- **片段**：原文照抄（不改写/不拼接/不翻译），可含必要条件。

### 第 6 步 · 图谱查询（决定「查得到」）

**至少 3 个真实查询**，且必须是**图谱能回答的**、有意义的查询：

| 查询类型 | 例 | 结果形态 |
|---|---|---|
| 实体邻域 | 「N 掺杂 TiO2 被用来做什么？」 | 子图：该节点 + 一跳边 + 邻居 |
| 多跳路径 | 「哪些方法→指标→结论构成链？」 | 子图：2–3 跳路径 |
| 类型聚合 | 「所有材料类节点及其性能指标」 | 子图：按 type 过滤 |
| 比较 | 「两篇论文对同一指标的结论是否一致？」 | 子图 + `contradicts` 边 |
| 别名解析 | 「P25 在这两篇里指同一对象吗？」 | 子图 + `alias_record` 引用 |

每个查询记录：`query_id`、`query`（自然语言）、`query_type`、
`result_node_ids`、`result_edge_ids`、`answer`（一句话结论）、
`evidence_summary`、`undetermined`（**该查询中无法从图谱确定的部分**）。

**必须列的 `undetermined`**：查询想得到但图谱没有证据支撑的内容。
例如「N 掺杂是否也提升 UV 活性？」→ 图谱里没有该边 → 如实写「图谱无此关系，
原文未比较 UV 下掺杂/未掺杂差异」。

### 第 7 步 · 增量更新（如任务涉及）

若输入含既有图谱或要求追加论文：

- **保留既有节点/边的 id 不变**（`N1..Nn` 不重排、不复用）。
- 新节点从 `N(n+1)` 起；新边从 `E(m+1)` 起。
- 对每条新边判定与既有边的关系：`new`（全新）/ `merged`（并入已有同义边）/
  `conflicting`（与既有边矛盾）/ `duplicate`（重复，丢弃）。
- 合并同义边时：保留原 `edge.id`，把新证据追加到 `evidence`，
  在 `update_record` 记 `action: merged`。
- 冲突时：**两条边都保留** + `conflicts[]` 记冲突 + 在查询结果里说明。
- 导出可读图谱：`graph_export`（JSON 邻接表 / DOT / Mermaid 任一，纯文本）。

### 第 8 步 · 产出与自检

写 `/app/output/result.json`。顺序：`status` / `status_reason` → `sources[]`
→ `nodes` → `edges` → `alias_record` → `queries` → `conflicts`
→ `undetermined_relations` → `uncertainties`。

有余量时跑**一次** `python3 src/selfcheck.py /app/output/result.json`，
只修结构问题，**不要为过自检而改实体或关系内容**。

## 输出契约

```json
{
  "case_id": "<原样回填；无则 unknown>",
  "status": "success|partial|unable",
  "status_reason": "<partial/unable 必填：建到哪一步、卡在哪>",
  "sources": [{
    "paper_id": "<DOI 或内部 id>",
    "title": "", "authors": [], "year": null, "venue": null,
    "version": "unknown", "license": null,
    "location_scheme": "JATS|section|line",
    "retrieved_from": "/input/primary-material.json"
  }],
  "nodes": [{
    "id": "N1",
    "type": "researcher|material|method|task|metric|finding",
    "canonical_name": "",
    "aliases": [],
    "description": "<一句话，基于原文，不添加常识>",
    "source_anchors": [{
      "paper_id": "", "location": "JATS p-014",
      "snippet": "<原文片段>", "note": ""
    }]
  }],
  "edges": [{
    "id": "E1",
    "subject": "N1", "predicate": "uses|produces|measures|improves|reduces|outperforms|compares_with|supports|contradicts|part_of|applied_to|requires|reports|associated_with|causes|other:<动词>",
    "object": "N2",
    "direction": "subject_to_object",
    "conditions": ["<体系/剂量/条件>"],
    "evidence": {
      "paper_id": "", "location": "JATS p-014",
      "snippet": "<原文片段>",
      "strength": "direct|inferred"
    },
    "note": ""
  }],
  "alias_record": [{
    "action": "merge|keep_distinct|uncertain",
    "node_ids": ["N1", "N5"],
    "canonical_id": "N1",
    "aliases_merged": ["N doped TiO2"],
    "basis": "<四要素：依据/锚点/置信度/保留理由>",
    "confidence": "high|medium|low"
  }],
  "queries": [{
    "query_id": "Q1",
    "query": "<自然语言查询>",
    "query_type": "neighborhood|path|aggregate|compare|alias",
    "result_node_ids": ["N1"],
    "result_edge_ids": ["E1"],
    "answer": "<一句话结论>",
    "evidence_summary": "<支撑该结论的证据定位>",
    "undetermined": "<该查询无法从图谱确定的部分>"
  }],
  "conflicts": [{
    "conflict_id": "C1",
    "node_ids": [], "edge_ids": [],
    "description": "<冲突内容：哪条结论/关系互相矛盾>",
    "resolution": "<处置：并列保留 / 取证据更强 / 标 uncertain>"
  }],
  "undetermined_relations": [{
    "subject": "N1", "object": "N9",
    "candidate_predicate": "improves",
    "why_undetermined": "<原文只共现/只推测/证据不足>"
  }],
  "uncertainties": []
}
```

## 硬性要求

- **节点必须真实出现在文中**：`source_anchors[].snippet` 是原文片段；
  抽不出锚点 → 该节点不建。
- **每条边必须有 `evidence`**（含 `location` + `snippet` + `strength`）；
  无证据 → 不建边，进 `undetermined_relations`。
- **不得用常识补全**：不出现在文中的实体、文中未陈述的关系一律不产。
- **关系方向与条件正确**：`improves`/`reduces` 方向不可颠倒；
  条件（体系/剂量/对照）进 `conditions`，不丢。
- **共现 ≠ 关系**：同段出现只算 `contextual`，**不建边**。
- **对齐可解释**：每个 `merge` 必给 `basis` 四要素；没依据 → `uncertain` 不合并。
- **跨篇元数据独立**：每篇 `sources[]` 独立，**根 DOI/作者不套用**；
  位置用输入现成体系，**不自造页码**。
- **≥3 个查询**，每个都有 `result_node_ids` / `result_edge_ids` /
  `undetermined`；查询结果里的每个 id 必须真实存在于 `nodes`/`edges`。
- **不推断未提供的数据**（图像像素、补充附件、底层数值）。
- 契约字段全部出现；可增字段，不可少。

## 降级与异常

按此顺序牺牲，每一步写进 `status_reason`：

1. 先保证 `nodes` + `edges` + 3 个 `queries` 完整。
2. `description` / `basis` / `answer` 缩成一句话，**不删节点或边**。
3. 只能读到一篇（另一篇无文本）→ 建单篇图谱，`status=partial`，
   说明第二篇缺失原因；**不猜第二篇内容**。
4. 完全读不出正文才 `status=unable`。

| 情况 | 处置 |
|---|---|
| 第二篇材料缺失/无文本层 | 单篇图谱 + `partial` + 说明；**不猜** |
| 根元数据属第一篇 | 每篇独立 `sources[]`，**不套用** |
| 位置是 JATS ID 无页码 | 用 JATS ID，**不自造页码** |
| 公式/上下标线性化 | 照抄线性化文本，`note` 说明 |
| 两篇同实体结论相反 | 两个 finding 节点 + `contradicts` 边 + `conflicts` |
| 缩写未定义且上下文歧义 | `uncertain`，不合并，进 `alias_record`/`uncertainties` |
| 同名不同对象（跨篇） | `keep_distinct` + 冲突记录 |
| 只共现、无陈述关系 | 建 `undetermined_relations`，**不建边** |
| 原文只有推测（`may`/`speculate`） | 可建边但 `strength: inferred` + `note` 标推测 |
| 查询答案超出图谱 | `undetermined` 如实写「图谱无此关系」 |
| 图像/附件/底层数据不可得 | **不推断数值**，进 `uncertainties` |
| 增量更新与既有 id 冲突 | 保留既有 id，新 id 顺延，记 `update_record` |
| 判断不了该不该合并 | **不合并**，`uncertain` 进 `uncertainties` |

## 自查清单（交付前逐项确认）

- [ ] `result.json` 存在；`case_id` 已回填；`output_contract` 字段齐全
- [ ] 每个节点都有 ≥1 个 `source_anchors`（含 `paper_id` / `location` / `snippet`）
- [ ] 每条边都有 `evidence`（含 `location` / `snippet` / `strength`）
- [ ] 所有 `snippet` 是原文片段，非改写/拼接/翻译
- [ ] 节点类型限于 6 类；无「常识补全」的实体
- [ ] 边 predicate 在受控表内（或 `other:<原文动词>`）；方向与原文一致
- [ ] 共现/转述/推测**没有**建成 `direct` 边
- [ ] `sources[]` 每篇独立；根 DOI/作者未套用到第二篇
- [ ] 位置用现成体系；无自造「Page 1」
- [ ] 每个 `merge` 有 `basis` 四要素；无误并（同缩写不同义、同名不同人）
- [ ] ≥3 个查询，均有 `result_node_ids`/`result_edge_ids`/`undetermined`
- [ ] 查询结果里的 id 与 `nodes`/`edges` 真实对应（无悬空引用）
- [ ] 冲突已进 `conflicts[]`；无法确定的关系已进 `undetermined_relations`
- [ ] 所有判断不出处已进 `uncertainties`，没有假装确定
- [ ] 有余量时跑过 `python3 src/selfcheck.py /app/output/result.json`

## 判定优先级

1. **不编造**（实体、关系、元数据都要在原文找得到）——与之冲突的「更丰富」一律放弃
2. **关系有证据**（direct/inferred 诚实；共现不建边）> 边的数量
3. **实体对齐正确**（宁不并，不错并）> 节点去重率
4. **可回溯**（位置 + 片段）> 描述完整性
5. **查询可回答**（≥3 个真实查询 + 如实列 undetermined）> 图谱规模

**图谱小但每个节点每条边都追得回，优于图谱大却有一条是猜的。**

## 资源

- `SKILL.md`（本文件）：流程、契约、硬性要求、降级、自查
- `references/entity-extraction.md`：六类实体判据、粒度、禁抽清单、锚点写法
- `references/relation-extraction.md`：受控谓词、方向、条件、三层证据强度、共现陷阱
- `references/alias-resolution.md`：三级对齐判定、误并红线、跨篇同名冲突、四要素依据
- `references/graph-query.md`：查询设计模板（5 类）、子图抽取、`undetermined` 写法
- `examples/graph-examples.md`：10 组示意对照（实体/边/对齐/查询/反例）
- `examples/minimal-run/`：合成材料 + 示意输出（`case.json` / `result.json`）
- `src/selfcheck.py`：纯标准库结构自检（**只验结构，不生成内容**）
- `results/skill_manifest.json`：资源清单

依赖：Python 3.9+（仅标准库，自检可选）。实体识别、关系抽取与查询执行
**由你按上述规则完成**，不依赖任何外部脚本、NLP 库或网络。
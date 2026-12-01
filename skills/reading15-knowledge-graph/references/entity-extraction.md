# 实体识别判据

本文件解决「抽得准」：实体必须**真实出现在论文中**，
**不得由模型凭常识补全**。

## 1 六类实体与判据

### `researcher`（研究者/团队）

| 判据 | 例 |
|---|---|
| 文中出现的本文作者 | 作者列表里的姓名 |
| 被引文献的第一作者（仅在文中明示时） | `Smith et al. reported ...` |
| 文中明确指称的课题组/机构 | `the Zhang group at ...` |

**不抽**：只在参考文献列表里出现、正文完全没提的作者。
**规则**：`researcher` 节点仅用于**正文陈述**里的研究者行为（`reports` / `uses` 边），
不用于给本文作者建节点（除非任务要求）。

### `material`（材料/物质/样品/数据集对象）

| 判据 | 例 |
|---|---|
| 具体化学物质/材料 | `N-doped TiO2`, `anatase`, `methylene blue` |
| 具体样品/批次 | `the 3 wt% sample` |
| 细胞系/物种/队列 | `HepG2 cells`, `C57BL/6 mice` |
| 具体数据集 | `the 2020 national survey` |

**粒度**：`N-doped TiO2` 与 `TiO2` 是两个节点，关系用 `part_of` 表达，**不合并且**。
`P25` 若文中未展开全称，`canonical_name` 就是 `P25`，**不要**扩写成
「Degussa P25」（那是常识补全；除非文中写了）。

### `method`（方法/技术/仪器/模型）

| 判据 | 例 |
|---|---|
| 表征手段 | `XPS`, `XRD`, `UV-Vis spectroscopy` |
| 合成/处理工艺 | `sol-gel`, `calcination at 450 C` |
| 计算模型/算法 | `first-order kinetics`, `DFT` |
| 统计方法 | `ANOVA`, `Kaplan-Meier analysis` |

**不抽**：`experiment`、`measurement`、`analysis` 这类泛化词（除非有具体限定）。

### `task`（任务/问题/应用场景）

| 判据 | 例 |
|---|---|
| 具体研究任务 | `visible-light dye degradation` |
| 应用场景 | `wastewater treatment` |
| 本文要解决的问题 | `band-gap narrowing`（若作为研究任务陈述） |

**不抽**：`research`、`study`、`work` 这类空词。

### `metric`（指标/度量）

| 判据 | 例 |
|---|---|
| 量化指标 | `degradation efficiency`, `apparent rate constant` |
| 性能量 | `band gap`, `specific surface area` |
| 统计量 | `p value`（仅当作为被报告的量） |

**不抽**：`result`、`value`、`performance`（无具体限定）。

### `finding`（结论/发现）

| 判据 | 例 |
|---|---|
| 论文明确陈述的结论 | `N doping narrows the band gap` |
| 具体观察结果（可独立陈述为命题） | `doped sample degraded 92% in 60 min` |

`finding` 节点**必须是可判真假的命题**，不是话题标签。
`finding` 与 `assertion`（nanopublication 里的断言）不同：
这里只需要一句话命题 + 证据锚点，不需要拆到原子级。

**不抽**：`the results are promising`、`further study is needed`（不可判真假）。

## 2 禁抽清单（抽了就扣分）

| 禁抽对象 | 原因 |
|---|---|
| 文中未出现的概念（常识补全） | 违反「真实出现」硬要求 |
| 泛化词（`sample`/`result`/`study`/`figure`/`table`） | 不是实体 |
| 纯数值（`92%`） | 数值属 `qualifier`，不是实体 |
| 章节标题 | 结构信息，不是实体 |
| 参考文献条目 | 除非正文陈述了该作者的工作 |
| 图表编号（`Fig. 3`） | 位置信息，进 `location` |
| 期刊名 | 是 `venue` 元数据，不是图谱实体 |

## 3 实体粒度规则

| 情形 | 处置 |
|---|---|
| 通用类 vs 具体实例（`doped TiO2` vs `N-doped TiO2`） | 两节点 + `part_of` 边 |
| 同一物质的不同样品（`3 wt% sample` / `5 wt% sample`） | 两节点（若文中有独立数据）或一节点 + `conditions` 记含量 |
| 缩写与全称（`XPS` / `X-ray photoelectron spectroscopy`） | 一节点，`canonical_name` 取文中**定义处**写法，另一写法进 `aliases` |
| 方法与其结果（`sol-gel` 与 `sol-gel prepared sample`） | 前者 method，后者 material，**不合并** |
| 指标与其数值 | 指标是 `metric` 节点，数值进边的 `conditions`/`qualifier` |

**判断粒度的一句话**：如果两者能各自连出**不同的边**，就是两个节点；
如果它们永远同进同出，考虑合并为 aliases。

## 4 锚点写法（每条实体必填）

`source_anchors` 每项：

```json
{"paper_id": "10.xxxx/yyyy",
 "location": "JATS p-003",
 "snippet": "Nitrogen-doped TiO2 (N-TiO2) was prepared by a sol-gel route.",
 "note": "缩写 N-TiO2 在此定义 -> 作为 alias"}
```

要求：

1. **至少 1 个锚点**，优先取**定义处/首次出现处**（缩写尤其重要）。
2. `snippet` 是**原文片段**（不改写/不拼接/不翻译），长度 1–2 句。
3. `location` 用输入现成体系：`JATS p-014` / `§Results ¶3` / `lines 88-89`。
   **不得**自造「Page 1」。
4. 跨篇实体：每个 `paper_id` 各给锚点（不要只给一篇的）。

## 5 缩写处理

- 文中给了 `全称 (缩写)` → 一节点，`canonical_name` = 全称或首次出现的完整写法
  （**取文中定义处的写法**），`aliases` 含缩写。
- 文中只出现缩写、从未展开 → `canonical_name` = 缩写本身，
  **不扩写**（除非同篇别处给了全称）。`uncertainties` 记「缩写未在文中展开」。
- 同一缩写在两篇指不同对象 → **两个节点**（见 `references/alias-resolution.md`）。
- 大写/小写/连字符差异（`XPS` / `xps` / `N-TiO2` / `N doped TiO2`）→ aliases，
  同一节点。

## 6 跨篇实体处理

| 情形 | 处置 |
|---|---|
| 同一实体在两篇都出现，名称一致 | 一节点，两篇各一锚点 |
| 名称略异但可判定同一 | 一节点 + alias，`alias_record` 记依据 |
| 名称相同但对象不同（不同体系/样品） | **两节点**，`alias_record` 记 `keep_distinct` |
| 一篇的实体被另一篇引用为他人工作 | 建 `reports` 边（引用者→被引工作），**不合并节点** |

## 7 判断不了怎么办

- 不确定是否算实体（如「the modified sample」指代不清）→ **不抽**，
  进 `uncertainties`。
- 粒度拿不准（合并还是拆分）→ **拆开 + `part_of` 边**（信息不丢，
  合并错了会丢信息）。
- 缩写冲突拿不准 → **不合并**（两节点 + `uncertain`），进 `uncertainties`。
- 实体是否文中真实出现拿不准 → 回原文找原句；找不到 → **不抽**。
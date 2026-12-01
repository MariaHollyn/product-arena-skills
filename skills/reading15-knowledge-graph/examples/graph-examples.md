# 图谱构建示例（标注为示例，非正式案例）

> 以下均为**示意**，用来说明抽取逻辑与字段写法，**不冒充正式评测结果**，
> 也不是预制答案。正式运行时必须读真实 `/input/case.json` 与材料文件。

## 1 实体：`N-doped TiO2` 与 `TiO2` 是两个节点

- 文中：`Nitrogen-doped TiO2 (N-TiO2) was prepared on a TiO2 anatase support.`
- ❌ 合并成一个节点（丢掉了"掺杂/基体"的层次）
- ✅
  - `N2 (material): canonical_name = "Nitrogen-doped TiO2"`, `aliases: ["N-TiO2"]`
  - `N1 (material): canonical_name = "TiO2 anatase"`
  - 边 `E1: N2 part_of N1`（`direct`，锚点同上句）

## 2 实体：缩写定义 → 合并；未定义 → 不扩写

- 文中：`X-ray photoelectron spectroscopy (XPS) confirmed ...`
  → 一节点 `method`，`canonical_name = "X-ray photoelectron spectroscopy"`，
  `aliases: ["XPS"]`。
- 文中只写 `P25`，全篇无全称 →
  `canonical_name = "P25"`，**不要**写成 `"Degussa P25"`（常识补全）。
  `uncertainties` 记「P25 未在文中展开，按原样建节点」。

## 3 关系：共现不建边

- 文中：`XPS and XRD were used to characterize the samples.`
- ❌ `E: XPS improves XRD`（共现，凭空关系）
- ✅ 两条 `uses` 边：
  - `E1: 本文材料/流程 uses XPS`（`direct`）
  - `E2: 本文材料/流程 uses XRD`（`direct`）
- 若文中另有一句 `The band gap determined by UV-Vis decreased with N content` →
  可建 `E3: N content reduces band gap`（`direct`，锚点该句）。

## 4 关系：比较必须诚实标 `inferred`

- 文中：`The N-doped sample reached 92% degradation within 60 min, whereas the
  undoped sample reached 48% under the same conditions.`
- 建边：`E7: N2 improves metric(degradation efficiency)`，`strength: inferred`，
  `note: "由两组降解率推得，原文未直说 outperforms"`。
- **不要**标 `direct`——原文没给「优于」的判定词。

## 5 关系：转述他人工作 → `reports` 边，不是本体边

- 文中：`Smith et al. reported that N doping narrows the band gap of anatase [5].`
- ✅ 建 `researcher(Smith et al.)` 节点 + `finding("N doping narrows the band gap of anatase")` 节点
  + `E: researcher reports finding`（`direct`）。
- ❌ 建 `E: N doping reduces band gap` 标 `direct`（那是把转述当原始证据）。
- 若要建本体边，须 `strength: inferred` + `note: 证据为本文转述，原始证据在 [5]`。

## 6 对齐：跨篇同名要 `keep_distinct`

- 第一篇：`P25` = 商用基准材料（文中 `commercial P25 benchmark`）。
- 第二篇：`P25` = 自制第 25 号样品（文中 `sample P25 of the prepared series`）。
- ❌ 合并成一个节点。
- ✅ 两节点 + `alias_record`：
```json
{"action":"keep_distinct","node_ids":["N6","N14"],"canonical_id":null,
 "aliases_merged":[],
 "basis":"两篇 `P25` 指不同对象：第一篇为 commercial benchmark（JATS p-005），
 第二篇为自制 series 的第 25 号样品（JATS p-009）；同名但无共同 DOI/作者/定义，
 按 distinct 保留。confidence: high。",
 "confidence":"high"}
```

## 7 冲突：两篇结论相反要并列保留

- 第一篇 finding：`F1: N doping narrows the band gap by ~0.3 eV`（JATS p-012）
- 第二篇 finding：`F2: N doping does not change the band gap`（JATS p-016）
- ✅ 两节点 + `E: F1 contradicts F2`（`direct`，两侧证据都挂），
  `conflicts[]` 记：
```json
{"conflict_id":"C1","node_ids":["F1","F2"],"edge_ids":["E20"],
 "description":"两篇对 N 掺杂是否改变带隙的结论相反。",
 "resolution":"并列保留两条 finding 与 contradicts 边；差异可能来自 N 含量与
 制备温度（第一篇 3 wt%/450C，第二篇 0.5 wt%/300C），已在 conditions 记录。"}
```
**不要**挑一个「更可信」的删掉——除非任务明确要求，且要有依据。

## 8 查询：`neighborhood`

```json
{"query_id":"Q1",
 "query":"N-doped TiO2 被用于什么任务、用什么方法表征？",
 "query_type":"neighborhood",
 "result_node_ids":["N2","N5","N7","N9"],
 "result_edge_ids":["E3","E4","E9"],
 "answer":"N-doped TiO2 被用于 visible-light methylene blue degradation（applied_to, E3）；
  用 XPS（uses, E4）与 UV-Vis（uses, E9）表征。",
 "evidence_summary":"E3: JATS p-011；E4: JATS p-007；E9: JATS p-008。",
 "undetermined":"图谱未包含该材料在 UV 照射下的性能——原文只报告可见光条件。"}
```

## 9 查询：`compare`（跨篇）

```json
{"query_id":"Q3",
 "query":"两篇论文对 N 掺杂是否改变 TiO2 带隙的结论是否一致？",
 "query_type":"compare",
 "result_node_ids":["F1","F2","N3"],
 "result_edge_ids":["E20","E21","E22"],
 "answer":"不一致：第一篇报告带隙缩小约 0.3 eV（supports, E21），
  第二篇报告无显著变化（supports, E22），两者由 contradicts 边（E20）连接。",
 "evidence_summary":"F1 证据 JATS p-012；F2 证据 JATS p-016。",
 "undetermined":"两篇 N 含量与制备温度不同（3 wt%/450C vs 0.5 wt%/300C），
  图谱无法判定差异是由哪个条件导致。"}
```

## 10 反例：把常识概念塞进图谱

- 文中根本没提 `photocatalysis` 这个词，只有具体反应与材料。
- ❌ 建节点 `N0 (task): photocatalysis`（常识补全）
- ✅ 只建文中真实出现的任务：`visible-light methylene blue degradation`。
- 同理：文中没提「环境治理」「能源危机」，就不要建。

## 使用提示

示例只示范**抽取逻辑与字段写法**。正式运行时：
`nodes`/`edges` 必须是**当前案例原文真实出现的实体与真实陈述的关系**；
`snippet` 必须是原文片段；`queries` 必须是**真实针对当前图谱执行过的查询**。
示例中的名称、数值、DOI**不得**出现在交付的 `result.json` 中。
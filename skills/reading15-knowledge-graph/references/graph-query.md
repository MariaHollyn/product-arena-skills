# 图谱查询设计与结果子图

本文件解决「查得到、回得去」：**至少 3 个真实查询**，每个有结果子图、
支撑证据，以及**查不到的关系如实列出**。

## 1 什么算「真实查询」

合格查询三条件：

1. **图谱能回答**（答案由节点+边推出，不是靠模型知识）。
2. **有意义**（研究者会真的问，而不是为凑数把节点名当查询）。
3. **有可核验结果**（`result_node_ids` / `result_edge_ids` + 证据定位）。

不合格查询：

| 反例 | 问题 |
|---|---|
| 「这篇论文讲了什么？」 | 是摘要任务，不是图谱查询 |
| 「列出所有节点」 | 不是查询，是导出 |
| 「N1 是什么？」 | 单节点读取，无子图，价值低 |
| 「N 掺杂是否提升 UV 活性？」（图谱无该边） | 可问，但必须如实写 `undetermined`，不能编答案 |

## 2 五类查询模板

### 2.1 `neighborhood`（邻域）

问：某实体被用来做什么 / 谁使用了它 / 它关联什么指标。

```
Q: "N-doped TiO2 在这两篇论文中被用于什么任务，用了哪些表征方法？"
结果子图：N(N-doped TiO2) + 一跳边 + 邻居节点
```

`answer` 写法：`"被用于 visible-light dye degradation（applied_to）；
经 XPS 与 UV-Vis 表征（uses）。"`

### 2.2 `path`（多跳路径）

问：方法→指标→结论的链路；或材料→方法→性能。

```
Q: "从 sol-gel 合成到 reported degradation efficiency，中间经过哪些节点？"
结果子图：2–3 跳路径，逐跳列边
```

`answer` 必须**逐跳**写清，不能只写端点。

### 2.3 `aggregate`（类型聚合）

问：所有材料类节点及其性能；所有 metric 及其被哪篇报告。

```
Q: "两篇论文各自报告了哪些指标？哪些指标是共同的？"
结果子图：metric 节点集合 + 各自的 measures/improves 边
```

### 2.4 `compare`（跨篇比较）

问：两篇对同一指标/同一实体的结论是否一致。

```
Q: "两篇论文对 N 掺杂是否缩小带隙的结论是否一致？"
结果子图：两个 finding 节点 + supports/contradicts 边
answer: 一致 / 相反 / 无法比较（条件不同）
```

### 2.5 `alias`（别名解析）

问：某缩写/别名在两篇里指同一对象吗。

```
Q: "`P25` 在第一篇与第二篇中指同一对象吗？"
结果子图：两节点 + alias_record 引用
answer: 同一 / 不同（给依据）
```

## 3 查询记录字段

```json
{"query_id":"Q1",
 "query":"N-doped TiO2 在这两篇论文中被用于什么任务，用了哪些表征方法？",
 "query_type":"neighborhood",
 "result_node_ids":["N2","N5","N7"],
 "result_edge_ids":["E3","E4","E9"],
 "answer":"N-doped TiO2 被用于 visible-light methylene blue degradation（applied_to, E3），并用 XPS（E4）与 UV-Vis（E9）表征。",
 "evidence_summary":"E3: JATS p-011；E4: JATS p-007；E9: JATS p-008。",
 "undetermined":"图谱未包含 N-doped TiO2 在 UV 照射下的性能关系（原文未单独报告）。"}
```

要求：

- `result_node_ids` / `result_edge_ids` 里每个 id **必须真实存在于** `nodes` / `edges`。
- `answer` 一句话，**每条断言后标边 id**（可核验）。
- 若有无法确定的部分，`undetermined` 必须非空字符串。

## 4 结果子图抽取规则

从查询出发做**受限遍历**：

| 查询类型 | 遍历深度 | 边类型过滤 |
|---|---|---|
| `neighborhood` | 1 跳 | 该节点的所有入边/出边 |
| `path` | 2–3 跳 | 只沿语义连贯的谓词（如 `uses`→`measures`→`improves`） |
| `aggregate` | 0–1 跳 | 按 `node.type` 过滤 + 其直接边 |
| `compare` | 1–2 跳 | `supports`/`contradicts`/`compares_with` |
| `alias` | 0 跳 | `alias_record` 引用 |

**不要**把整张图当结果（那是导出，不是查询结果）。

## 5 `undetermined` 必须写什么

每个查询都要问自己：**这个问题里有哪些部分图谱回答不了？**

| 情形 | `undetermined` 写法 |
|---|---|
| 图谱无该边 | 「图谱未包含 X 与 Y 的关系（原文未陈述）」 |
| 只有共现无陈述 | 「原文仅同段提及 X 与 Y，未陈述其关系，未建边」 |
| 条件不同无法比较 | 「两篇的体系不同（一篇 in vitro 一篇 in vivo），无法直接比较」 |
| 只有一篇有数据 | 「第二篇未报告该指标」 |
| 原文为推测 | 「原文为 speculate 表述，只能给出 inferred 关系」 |

**`undetermined` 为空**只在查询的所有部分都被图谱完整回答时成立——
但通常至少有一条边界，**为空要能说出理由**。

## 6 至少 3 个查询的类型搭配

推荐组合（覆盖不同能力）：

1. `neighborhood`——证明实体邻域可用。
2. `path`——证明多跳推理可用。
3. `compare` 或 `alias`——证明跨篇对齐/冲突处理可用。

**不要** 3 个都是 `neighborhood`（同质，体现不出图谱能力）。
**不要**为凑数写 5 个查询让每个都很浅。

## 7 增量更新后的查询

追加论文后：

- 旧查询的 `result_*` **可能变多**：更新为新结果集，并在 `note` 说明新增了什么。
- 新增查询应覆盖「跨篇」能力（compare/alias），因为增量后才有跨篇证据。
- 查询 id 不复用；`Q4..Qn` 顺延。

## 8 判断不了怎么办

- 查询答案依赖图谱外的知识 → **不写进 answer**，写进 `undetermined`。
- 查询结果为空（图谱里确实没有）→ 如实写 `result_*: []` +
  `answer: "图谱中无匹配结果"` + `undetermined` 说明原因。
  **不要**为了「有结果」临时造节点。
- 查询涉及的关系原文只有推测 → answer 里标 `inferred` 并说明。
- 拿不准查询是否有意义 → 换一个：查询要能被研究者真的用上。
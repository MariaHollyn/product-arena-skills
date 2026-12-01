# 章节地图与 `key_elements` 枚举

「按论文自己的结构」不是让你随便分节，而是先建立**与原文一致的章节地图**，
再逐节填摘要。地图错了，整份笔记的检索顺序与可比较性都会错。

## 一、地图结构

```json
{"section_id": "S2.1",
 "title": "2.1 Materials",
 "title_translated": "2.1 材料（可省）",
 "anchor": "p3",
 "order": 3,
 "level": 2,
 "subsections": ["S2.1.1", "S2.1.2"]}
```

| 字段 | 规则 |
|---|---|
| `section_id` | `S{主}` 或 `S{主}.{次}` 或 `S{主}.{次}.{末}`，与原文编号对应 |
| `title` | **原文标题照抄**（大小写、标点照抄）；无标题的章节用首个主题短语 + `notes` 说明 |
| `anchor` | 节起始页；跨页写 `p6–p8` |
| `order` | 阅读顺序整数，从 1 起，无跳号 |
| `level` | 1=一级节，2=二级节，3=三级节 |

## 二、编号四条

1. **有编号照抄**：原文 `3.2.1` → `S3.2.1`；不许简化成 `S4`。
2. **无编号按出现顺序编**：原文用 `Introduction / Methods / Results` 无数字时，
   编 `S1 / S2 / S3`，并在 `notes` 写 `"原文无编号，按出现顺序编号"`。
3. **不虚增层级**：原文两级就两级。把"3. Results"下的无标题段落硬拆成 `3.1/3.2` = 造假结构。
4. **不改顺序**：原文把"局限"放讨论里，就记在讨论节内，不另立末尾章节。

## 三、哪些章节入 `section_summaries`

| 章节 | 是否入 | 处置 |
|---|---|---|
| 标题/作者/单位 | 否 | 进 `paper_card` |
| Abstract | **是**（建议单列 `S0` 或按原文） | 摘要单独一条，`key_elements` 可含 `question`/`result`/`conclusion` |
| Introduction | 是 | `key_elements` 多为 `question`/`comparison` |
| Methods（含子节） | 是，**子节各一条** | `key_elements` = `method`/`data` |
| Results | 是，**子节各一条** | `key_elements` = `result`/`comparison` |
| Discussion | 是 | `interpretation`/`limitation`/`comparison` |
| Conclusion | 是 | `conclusion`/`contribution` 相关 |
| Acknowledgements | 否 | 跳过，`coverage` 不计入 `missing_sections`（在 `notes` 说明） |
| References | 否 | 跳过 |
| Supplementary | 是（若提供且有实质内容） | 标 `S-S1...`，`notes` 注明补充材料 |
| Appendix | 是（若含数据/推导） | 标 `S-A1...` |

`coverage.sections_total` 只计**入表章节**，不含致谢/参考文献。

## 四、`key_elements` 枚举（固定八项）

| 值 | 含义 | 判据：该节是否有这类内容 |
|---|---|---|
| `question` | 问题/假设/目标 | 出现"we aim to / 本文目的 / hypothesis" |
| `data` | 数据/样本/材料 | 出现样本描述、材料来源、数据来源 |
| `method` | 方法/条件/仪器/模型 | 出现操作步骤、参数、仪器型号 |
| `result` | 结果（含数值方向） | 出现数值、图表结论、"increased/decreased" |
| `interpretation` | 作者解释/机制假设 | 出现"this is because / we attribute / likely mechanism" |
| `comparison` | 与文献/对照组比较 | 出现"compared with / in contrast to / previous studies" |
| `limitation` | 局限/边界条件 | 出现"limitation / only / cannot exclude / future work" |
| `conclusion` | 该节小结论 | 出现"therefore / these results indicate / in summary" |

**一节通常 1–3 个值**，不要全填。填 `interpretation` 必须有作者解释句；
把纯结果节填 `interpretation` = 把你的推断算作作者的话。

## 五、图表归属

图表登记到其**所在章节**（或首次被引用的章节）：

```json
"figures_tables": ["Fig. 1", "Table 1"],
"figure_locations": [{"id": "Fig. 1", "anchor": "p5", "cited_at": "S3.1"}]
```

规则：

- 编号**照抄**（`Fig. 3b` / `Table 2` / `Scheme 1` / `Fig. S1`），不改不重排。
- 图在 A 节但正文在 B 节引用：`anchor` 记图所在页，`cited_at` 记引用节。
- **只登记、不描述图里画了什么**，除非标题文字明确写了。看图需图像能力，
  读不出内容就只记编号 → 相关 item 的 `claim` 不得依赖图内细节。

## 六、节摘要写法模板

```
① 这节做了什么/在论证什么（1–2 句）
② 用了什么/得到什么（含数值方向与条件，1–2 句）
③ 在全文论证中的位置（1 句：为哪节铺垫/反驳哪说/给出机制）
```

**禁止**：把摘要抄成该节第一段的复述；引入后文才出现的信息；
在方法节写结果；在结果节写"这证明了本文的价值"。

## 七、章节地图的实证检查

1. `order` 连续、无跳号、无重复。
2. `section_summaries` 顺序按 `order` 升序。
3. 原文每个有实质内容的一级节都有对应条目（对照"目录/小标题"逐一打勾）。
4. `coverage.sections_total` == 地图条目数；`sections_summarized` == 已写条数。
5. 抽查 2 节 `anchor` 页码，翻回原页确认该节确实起于该页。
6. 抽查 1 个 `key_elements` 判定：该节确实含该类内容。
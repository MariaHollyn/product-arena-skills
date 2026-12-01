# 锚点：节 / 段 / 页 / 图表

锚点是"可检索 + 可审计"的支点。没有锚点的笔记只能当读后感，不能当证据。

## 一、锚点格式族

| 层级 | 格式 | 例 | 何时用 |
|---|---|---|---|
| 页 | `p{页}` | `p7` | 卡片字段、章节起始 |
| 页范围 | `p{起}–p{止}` | `p6–p8` | 跨页章节 |
| 栏-段 | `p{页}c{栏}¶{段}` | `p7c1¶2` | 精确到正文段（最常用） |
| 节-段 | `§{节}¶{段}` | `§3.1¶2` | 原文有显式编号时，可与页锚互指 |
| 图 | `Fig. {n}{子图}` | `Fig. 3b` | 图引用 |
| 表 | `Table {n}` | `Table 2` | 表引用 |
| 式 | `Eq. ({n})` | `Eq. (4)` | 公式 |
| 补充 | `Fig. S{n}` / `Table S{n}` | `Fig. S1` | 补充材料，`S` 不可丢 |

**页码**：用 PDF **物理页序**；与期刊印刷页码不同时，在 `notes` 注明
`"PDF 物理页 n = 印刷页 m"` 一次即可，后续统一用物理页。

## 二、三种锚点的分工

| 用途 | 首选锚点 | 理由 |
|---|---|---|
| `section_summaries.anchor` | 页/页范围（如 `p6–p8`） | 一节是一段页范围，便于快速翻查 |
| `knowledge_items.anchor` | 栏-段（如 `p7c1¶2`）或 节-段（`§3.1¶2`） | 断言要精确定位到那一句 |
| `evidence.figure_or_table` | `Fig. 3b` / `Table 2` / `-` | 图表编号即位置 |
| `paper_card.limitations[].anchor` | 栏-段 | 局限句要能引原句 |
| `uncertainties.location` | 任意锚点或 `K{id}` | 可定位即可 |

**一节一锚，一断一锚**：summary 用页范围，item 用段级。混用会让审计变慢。

## 三、`evidence.quote` 规范（**最严的一条**）

```json
"evidence": {"quote": "the degradation efficiency reached 92% within 60 min",
             "figure_or_table": "Fig. 3b"}
```

| 规则 | 说明 |
|---|---|
| **逐字** | 从原文复制，不改大小写、不改标点、不转述、不合并两句 |
| **长度** | ≤ 60 词（够支撑断言即可），过长会掩盖"引文其实不支持该断言" |
| **自足** | 单独看这句能支撑 `claim` 的方向；只有"显著"没有数值不足以支撑数值断言 |
| **可检** | 第三人能在该锚点页用字符串搜索命中 |
| **一个引文一条 item** | 同一句引文支撑两个断言 → 拆两条 item（可共用引文） |

**禁止**：
- 用省略号拼接不相邻两句：`"...increased...reached 92%..."`（掩盖上下文）
- 把 `may` 段的引文用来支撑 `does` 的断言
- 引文来自摘要却声称来自正文（锚点写正文页）
- 自己润色引文（`didn't` → `did not` 也不许，逐字就是逐字）

## 四、跨页 / 跨栏的处置

| 情形 | 锚点怎么记 |
|---|---|
| 一句话跨页 | 记起始页 `p7c2¶4`，`notes` 注明"该句续至 p8c1" |
| 一节跨页 | 页范围 `p6–p8` |
| 双栏页 | 必带栏号 `c1`/`c2`；右栏首段是常见漏读点 |
| 图表在页边/浮动 | `anchor` 记其印刷所在页，`cited_at` 记引用节 |
| 跨章续接 | 不合并章节；各自记锚 |

## 五、图表登记表（建地图时一次做完）

```json
"figures_tables": [
  {"id": "Fig. 1", "type": "figure", "anchor": "p5", "cited_at": ["S3.1"],
   "caption_excerpt": "UV-Vis diffuse reflectance spectra"},
  {"id": "Table 2", "type": "table", "anchor": "p8", "cited_at": ["S3.2"],
   "caption_excerpt": "Rate constants under different dye concentrations"}
]
```

- `caption_excerpt` 只抄**标题文字**（可译），不描述图内趋势。
- 图内数值读不出 → 不记 `caption_excerpt` 之外的任何内容，相关 item 标 `unverified`。

## 六、锚点失效的兜底

| 情况 | 兜底 |
|---|---|
| 纯文本无页码 | 用 `§{节}¶{段}`；`status_reason` 声明"材料无页码，锚点为节+段序" |
| 无栏信息但明显双栏 | 按阅读顺序推断，`confidence=medium`，入 `uncertainties` |
| PDF 缺页 | `coverage` 记缺页范围，`status=partial`，`uncertainties` 记录未知内容 |
| 章节无编号 | `S1/S2...` 按出现顺序 + `notes` 声明 |
| 图号重复（正文 Fig.1、补充 Fig.1） | 补充材料强制加 `S` 前缀 |

## 七、锚点自检（第 6 步必做）

```
1. 每个 section_summaries 条目 anchor 非空且格式合法
2. 每个 knowledge_items 条目 anchor 非空，且落在该 item 的 section 页范围内
3. evidence.quote 能在 anchor 所指页/段命中（抽查 3 条）
4. 所有引用的图表编号在 figures_tables 登记表中存在
5. anchor 无三处以上指向同一段落（过度集中 = 可能批量粘贴同一段凑数）
```
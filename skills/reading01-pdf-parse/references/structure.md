# references/structure.md — 章节层级、元数据、题注、参考文献

> 本文件是 `SKILL.md` 第 4 步的展开。核心：**结构是派生的，不是另造的**。
> 每个 heading 先用 blocks 判出来，再派生 `sections[]`；`block_id` 是唯一事实来源，
> 不许在 `sections[]` 里重写一份标题文字。

## 1 标题识别：先正则，再字号，最后词表

**优先级**（命中即停，避免双重命中）：

1. **编号正则**：`^(\d+(?:\.\d+){0,3})\.?\s+\S` —— `1.`、`2.3`、`3.1.2`、`4.2.1.1`。
   注意排除：`1)`、`(1)`（列表项）、`2020.`（年份）、`3.5 eV`（数值+单位）——后者的 `.` 后面紧跟数字。
2. **字号/字重对比**：`size ≥ 正文 size × 1.15` 或 `flags & BOLD`，且行宽 ≤ 正文宽 × 0.6、词数 ≤ 12、
   无句末标点 `.?!`。
3. **词表命中**（无编号的固定节）：`Abstract|摘要|Keywords|关键词|Introduction|引言|Aims|Objectives|
   Materials and Methods|材料与方法|Methods|方法|Results|结果|Discussion|讨论|Conclusion|Conclusions|结论|
   References|参考文献|Bibliography|Acknowledg(e)?ments?|致谢|Author Contributions|作者贡献|
   Appendix|附录|Supplementary|补充材料|Supporting Information`。命中词表时**不受字号限制**
   （有的期刊把 Abstract 排得比正文还小）。

**排除清单**（这些不是 heading，即使字号大）：

| 形态 | 例子 | 为什么不是 |
|---|---|---|
| 图/表题注 | `Fig. 1. …`、`Table 2. …` | 是 `caption` 块 |
| 脚注 | 页底小字 | 是 `footnote` 块 |
| 跨栏块里的强调句 | 摘要首句加粗 | 仍在段落内 |
| 页眉页脚残影 | 期刊名 | 已进 `running_headers_footers` |
| 公式编号行 | `(3)` | 是 `formula` 块 |

## 2 层级（level）的确定

**规则一：有编号就用编号段数。** `1` → 1；`2.3` → 2；`4.2.1` → 3。这是**最可靠**的层级来源，
即使字号不符合视觉层级（有的期刊所有级别同字号），也以编号为准。

**规则二：无编号按字号 rank 归一。** 收集全文档 heading 候选的 `size`，去重降序排名，
rank 1 = 最大 = level 1。**同字号不同级别的情况**（部分期刊只用字重区分）：
加粗 → 高一级，斜体小标题 → 低一级，需在 `reading_order.notes` 或 `uncertainties` 声明依据。

**规则三：分层不清就不分层。** 同一 rank 下无法区分父子，**一律 level 1** 并进 `uncertainties`
（"第 3 节下级标题字号相同，未区分 level"）。**虚增层级比层级少更糟**——下游按 level 切分时
会把一个节切成两个。

**编号断档**：原文 `1`, `2`, `4`（跳过 3）→ **照抄**，不改号、不补号；在 `uncertainties` 记
"原文编号跳 3，未改写"。编号重复（两个 `2.1`）→ 照抄 + 标记，不要自造 `2.1a`。

## 3 `sections[]` 派生规则

```json
{"section_id": "S2.1", "title": "Materials and Methods", "number": "2.1",
 "level": 2, "page_start": 3, "page_end": 4,
 "heading_block_id": "p03-b004", "parent_id": "S2"}
```

- `section_id` 用编号本身（`S` + number），无编号用出现顺序 `S1, S2…` 并在 `notes` 声明；
- `title` **照抄** heading 块原文，不翻译、不改大小写、不去掉编号前缀（原文标题含 `2.1` 就保留）；
- `page_start` = heading 块所在页；`page_end` = 下一个同级或更高级 heading 的**前一页**
  （跨页章节 naturally 覆盖多页）；文末章节 `page_end` = 末页；
- `parent_id` 由编号前缀推：`2.1` 的父是 `2`，`2.1.3` 的父是 `2.1`；无编号按 level 就近归属；
- **不重写 title**：标题里的特殊字符（`α`、`<sup>`）按 `fidelity.md` 规则处理。

## 4 摘要与关键词

- **摘要**：`Abstract` heading 之后的段落块（可能 1–3 段）；若摘要是**行内粗体开头**
  （`Abstract—Text…` 或 `摘要：…`），则整段作为一个 `paragraph` 块，并**同样**把文本存
  `document.abstract`（两处都有，不冲突：block 供回指，document 供快取）。
- **关键词**：`Keywords`/`关键词` heading 后的一行；分隔符 `;`、`,`、`·`、`|` 都见过——
  按原文切分，**不合并同义词**。
- **不代写摘要**：原文没有 Abstract → `document.abstract = ""` + `uncertainties` 记一句，
  **不许**用正文开头几句"合成"一个摘要。这是最容易被抽查发现的一类编造。

## 5 作者与单位

首页头部区（标题块之后、Abstract 之前）：

- `authors[]`：逐字照抄，保留上标标记（`Smith<sup>1</sup>` → 记 `"Smith"`，上标数字进 `affiliations` 映射）；
- `affiliations[]`：逐条照抄单位全名，保留编号前缀（`1 Department of …`）；
- 上标映射：正文的 `1,2` 与单位编号对应，写 `document.author_affiliation_map`（可选扩展键）；
- **不确定就不猜**：作者名被断行（`Zhang,\nWei`）→ 拼成 `Zhang, Wei` 并在 `change_log` 记；
  名字里的连字符（`Jean-Pierre`）保留，不要拆成两人。

## 6 题注（caption）与图位

**题注识别**：`^(Fig(ure)?\.?|FIGURE|Table|TABLE|图|表)\s*[0-9]+[.:]?`（也接受 `图 1`、`表2`）。

- `kind="caption"`；`ref_id` 指向 `figures[]` / `tables[]` 的 id；
- 文字**逐字**，含括号内说明（`(a) … (b) …`）、单位、`(continued)`；
- 题注可能在图**上方**（表常见）或**下方**（图常见）——两种都要认，按相对位置记
  `caption_position: "above|below"`。

**图位**：图没有独立 block kind，用 `figures[]`：

```json
{"figure_id": "F1", "page": 2, "label": "Fig. 1",
 "caption": "<逐字>", "caption_block_id": "p02-b015",
 "image_region": [90.0, 300.0, 520.0, 430.0],
 "text_in_figure": "none|read",
 "subfigures": [{"label": "(a)", "region": [...]}]}
```

- `image_region` 取页面 image block 的 bbox（`fitz` 的 `block["type"]==1`）；
- 图内文字**不臆测**：`text_in_figure` 只记 `"none"`（无文字层）或 `"read"`（真读到）；
  想知道图里画什么——**不写**，题面明确"不要求理解科学含义"；
- 组合图（a/b/c 分图）：`subfigures[]` 记各自 region，`text_in_figure` 逐个子图判断。

## 7 参考文献

**起止**：`References`/`参考文献`/`Bibliography` heading 到文末（或 `Appendix`/`附录`/`Supplementary`）。

**切条**（按可靠性排序）：

1. **行首编号**：`^\[?\d{1,3}[\]\.\)]\s` —— `1.`、`[1]`、`1)`、`(1)`；
2. **悬挂缩进**：后续行 `x0` 比首行 `x0` 大 ≥1 em（首行顶格、续行缩进）；
3. **作者年**（作者-年制）：`^[A-Z][a-z]+,\s+[A-Z]\.` 或 `^[A-Z][a-z]+\s+et\s+al\.`。

**结构**：

```json
{"ref_id": "R1", "index": "1", "page": 9, "block_id": "p09-b003",
 "text": "<逐字整条>", "authors": ["<照抄>"], "year": "2019",
 "title": "<照抄>", "venue": "<照抄>", "doi": null,
 "parse_status": "ok|partial|unparsed"}
```

- `text` **必须**逐字（含标点、`et al.`、页码区间、DOI 原样）；
- `authors/year/title/venue` 是**派生**字段：能拆就拆，拆不准就 `null` + `parse_status:"partial"`，
  **不许硬编**（把期刊名当标题是最常见错误）；
- `index` 照抄原文编号（`[12]` → `"12"`，`12.` → `"12"`）；
- 条数校验：末项编号 N 与条数 M，`N != M` 时在 `fidelity` 写清"编号 1–57，实切 54 条，缺 3 条"。

**跨页文献表**：继续切条，`page` 记该条**起始**页；一条跨页时 `block_id` 取起始块。

## 8 页眉页脚与印刷页码

已在 `reading-order.md` 详述，此处只强调结构侧的两条：

1. `running_headers_footers[]` 是**独立数组**，不进 blocks、不进 sections；
2. `page_label_map[]` 是 `document` 的必填扩展：PDF 页序（1 起）↔ 印刷页码（`S3`、`iv`、`第 5 页`）。
   二者不一致时**两列都写**，`page` 字段一律用 PDF 页序。

## 9 脚注

- 页底、字号 < 正文 0.9×、以 `\d` / `*` / `†` / `‡` / 上标数字开头、上方常有短分隔线；
- `kind="footnote"`，`text` 去掉行首标记（标记另记 `notes: "marker=1"`）；
- **不并入上方段落**：脚注被误缝合进正文后，正文那句会突然变成"…as shown¹ Samples were prepared"；
- 脚注跨页续行：同一标记在下一页继续 → `continued_from/to`。

## 10 元数据校验清单

- [ ] `title` 与首页最大字号块逐字一致（不是 PDF 文件名、不是 running header）
- [ ] `authors[]` 非空且逐字；有上标标记时已记映射或已声明未映射
- [ ] `affiliations[]` 与作者上标编号一致；缺失时留 `[]` + `uncertainties`
- [ ] `abstract` 是**原文**（或空串），不是合成摘要
- [ ] `pages_total` == PDF 实际页数；`page_label_map` 覆盖有印刷页码的页
- [ ] 每个 `sections[]` 有 `heading_block_id` 且该块 `kind=="heading"`
- [ ] `level` 与编号一致；不确定的已在 `uncertainties` 声明
- [ ] 每个 `caption` 块有 `ref_id`，且 `figures/tables` 里存在该 id
- [ ] `references[]` 条数与末项编号自洽，或已写 `fidelity`
- [ ] 无编造的 DOI / 年份 / 期刊名
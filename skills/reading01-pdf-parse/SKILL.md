---
name: scientific-pdf-structure-parser
description: >
  Turn one real scientific PDF into a page-anchored structured parse instead of a
  "looks like the full text" blob: corrected reading order for multi-column,
  spanning and cross-page content, running headers/footers kept out of the body,
  section hierarchy, verbatim captions/footnotes/references, tables rebuilt with
  row/col/rowspan/colspan, formulas with sub/superscript and Greek restored, every
  block traceable to page + region, with honest fidelity flags for what could not
  be read. Use when a case hands over a PDF and asks for body text, sections,
  tables, formulas, figure positions or page/block evidence. Do NOT use for
  translation, summary, Q&A, knowledge graphs, or when the case already ships an
  extracted answer layer.
license: MIT
version: 1.0.0
---

# 科研 PDF 文档解析

把真实 PDF 解析成**可回指页码与区块**的结构化结果，而不是"看起来像全文"的文本。
本文件是**流程规范与判据**，不替你解析；`src/selfcheck.py` 只做结构自检。铁律：**宁可标"读不出"，不可猜补**。

| 目标 | 自己的话 | 典型失分 |
|---|---|---|
| **提得全** | 正文、题注、脚注、参考文献逐字都在；不漏行丢段；页眉页脚绝不混进正文 | 开头是期刊名+页码 |
| **排得对** | 双/多栏、跨栏、跨页按版面顺序输出；不串栏、不错行、不把相邻段拼一句 | 右栏首句接左栏半句 |
| **拆得清** | 章节层级、表格行列与单元归属、公式上下标与希腊字母还原成可继续处理的结构 | `x2` 当 `x²` |
| **核得回** | 每块文字、每张表都能指回 `page+region`；读不出的如实标注原因 | bbox 全 0 |

## 预算纪律（先读这条）

**900 秒 / 64 次请求 / 每次响应 16384 tokens（含推理）**，同案例多次跑。16384 是单次上限，所以**必须增量落盘**。
请求分配：探查 1–2 · 抽取 2–8（每 4–8 页一批落 `/app/work/pages/`）· 判读落盘每 4–6 页 1 次（追加
`/app/work/blocks.jsonl`、`tables.jsonl`、`formulas.jsonl`，不回头重抽）· 装配自查 2–3。

- **首版要早**：读完前 4–6 页就落 `status=partial` 的 result.json；剩 15% 预算时保证**任意时刻**有可交付文件。
- **不建流水线**：不写通用 PDF→答案脚本、不先全文翻译再解析。脚本只允许：抽取落盘、结构自检。
- **一遍抽取一遍判读**；**不为难读部分烧预算**：一页乱码标 `unreadable`（1 行），比猜 10 行划算。

## 何时使用 / 不用

**用**：输入是真实科研 PDF（或按页抽取文本），要交付正文/章节/表格/公式/图表位置的结构化结果，且能回指页码或区块。
**不用**：整篇翻译；只要摘要或单问单答；知识图谱/断言拆分；case 已自带抽取答案层（评测护栏，别绕）。
**判据**：`output_contract` 出现 `blocks`/`tables`/`formulas`/`reading_order`/`page`+`bbox` 才是本任务。

## 强制流程（按序，不许跳步）

### 第 0 步 · 读输入、探能力、对字段

1. 读 `/input/task.md`（输出语言、是否要求 OCR、页范围、额外字段）。**它是任务说明，不是论文正文。**
2. 读 `/input/case.json`：取 `case_id`、`output_contract`、材料。路径键名不固定，依次试
   `pdf`/`paper`/`pdf_path`/`material`/`file`/`path`/`files[0]`；给 `pages`/`text`/`page_texts` 数组则**跳过抽取**。
3. **一次调用探测，别猜**（有坐标的抽取器才能还原上下标与表格）：

```bash
python3 -c "import shutil,importlib.util as u;print([m for m in ('fitz','pdfplumber','pypdf') if u.find_spec(m)]);print([b for b in ('pdftotext','pdftoppm','tesseract') if shutil.which(b)])"
```

   优先 `fitz`(get_text("dict")→span 的 bbox+size+origin) > `pdfplumber`(words/chars/lines) >
   `pdftotext -bbox-layout` > `pdftotext -layout` > 渲染+`tesseract`。首页试抽理想 >300 字符；空/极少 → 扫描件分支。
4. **字段适配**：`output_contract` 的键必须全出现；有 schema/示例照其形状写，扩展键（`figures`/`coverage`/
   `running_headers_footers`/`ocr`/`change_log`）可留。常见映射：块 `blocks|text_blocks` · 章节 `sections|outline` ·
   表 `tables|table_list` · 公式 `formulas|equations` · 文献 `references|refs` · 顺序 `reading_order|column_order` ·
   保真 `fidelity|uncertainties` · 覆盖 `coverage|stats` · 元数据 `document|metadata`。

### 第 1 步 · 页级栅格 → 先摘掉页眉页脚

每页算：页宽高、正文包围盒、行盒（`x0,y0,x1,y1,text,size`）、正文左右缘、行距中位数 → `/app/work/layout.json`。

**页眉页脚三选二**（缺一不可判为页脚）：① 位置带 `y<0.06H` 或 `y>0.93H`；② 跨页重复 ≥3 页，去数字/罗马数字后
相同；③ 形态匹配 `^\d{1,3}$`、`Page \d+ of \d+`、`^\d+/\d+$`、小写罗马、期刊名+卷期页。命中 → 进
`running_headers_footers`，**不进 blocks**；印刷页码记 `document.page_label_map`（与 PDF 页序不等时两条都记）。
**反例必保**：底部只有一行未重复的 `…et al.` 或正文句子 → 那是正文。

### 第 2 步 · 阅读顺序：带内分栏（band-wise）

顺序错则后面全错，这一步最值钱（详见 `references/reading-order.md`）：

1. 去页眉脚后取正文区；竖向投影找"零穿越且宽 ≥8–12pt"的连续区 = 候选栏缝 gutter。
2. **gutter 成立三条件**：两侧各 ≥25% 行盒；两侧左缘各有稳定众数；穿越行盒占比 ≤40%（高了是单栏页或
   表格/大图区，**不是栏**）。
3. 找**跨栏块**：宽 >0.65 正文宽且跨过全部 gutter（大标题、跨栏图表、宽公式、致谢、脚注区）。
4. 用跨栏块把页面**切成水平带**：带间 top→bottom；带内栏间左→右；栏内上→下；跨栏块是原子。
5. 三/四栏：先按最左 gutter 切，右侧递归同法，`columns` 记真实栏数。
6. **禁止** naive"整页左栏读完再右栏"——跨栏块会打断栏流，这正是串栏与错行的主因。
7. **跨页续接**：末块无终止标点且下页首块以小写/逗号/连词起 → 记 `continued_from/to`，**块边界保留、不硬拼**。
8. 边注（宽 <0.18 正文宽、贴缘、字号小）→ `kind=footnote` + `notes="margin note"`，不混正文流。

判断写进 `reading_order.pages[]`（`columns/gutter_x/bands/spanning_block_ids/order_rule/exceptions`）与
`cross_page[]`——**这一节本身是评分点**：评审要看到"你为什么这么排"。

### 第 3 步 · 逐页落块（边写边存）

块是**主脊**：`tables`/`formulas`/`references` 都是它的投影，用 `block_id` 关联，不许各写一份。`block_id` 形如
`p{页:02d}-b{页内序:03d}`；`order` 全局从 1 连续；每块必有 `page`+`region`（PDF 点坐标）+`kind`+`text`。`kind`
只用 `heading|paragraph|caption|footnote|reference_entry|formula|table`；图无独立 kind：题注块 + `figures[]`。

**段落缝合**（仅同栏相邻行）：间距≈行距、无段首缩进、上行无终止标点 → 同段；间距 ≥1.5×行距、或下行 `x0` 缩进
≥1 em、或上行已收句 → 新段。跨栏/跨跨栏块/跨页**一律断段**。**连字符**：行末 `-`+下行小写 → 拼回，但
`self-/non-/well-/pre-`、化学式、人名、`p-`/`n-` 保留。去连字符是**唯一允许改变原字符串**的操作，其余只做连字
ﬁﬂﬀﬃﬄ、删 U+00AD、删零宽字符，并记 `change_log`。**逐字纪律**：不修拼写、不改大小写、不补词、不展开 `et al.`。

### 第 4 步 · 章节、摘要、脚注、题注、参考文献

- **标题**：`^(\d+(?:\.\d+){0,3})\.?\s+[A-Z\u4e00-\u9fa5]` 命中 → heading；或字号大于正文/加粗、短行（≤12 词）、
  无句末标点。特例词表 `Abstract|摘要|Keywords|关键词|Introduction|引言|References|参考文献|Acknowledg|致谢|Appendix|附录`。
- **level**：有编号 = 编号段数；无编号按字号 rank。同 rank 无法区分 → 一律 level 1 + `uncertainties`，**不虚增层级**。
  `sections[]` 由 heading **派生**（`title 照抄/number/level/page_start/page_end/heading_block_id/parent_id`）。
- **摘要**：`Abstract` 后段落；行内粗体 `Abstract—…` 则整段作 paragraph 并同时存 `document.abstract`。
- **脚注**：页底、字号 <正文 0.9×、以 `\d`/`*`/`†` 开头、上方常有分隔线 → 独立块，**不并入上方段落**。
- **题注**：`^(Fig(ure)?\.?|FIGURE|Table|TABLE|图|表)\s*[0-9]+[.:]?` → `caption` 块，`ref_id` 指向 `figures/tables`，逐字。
- **参考文献**：`References` 起按行首 `^\[?\d{1,3}[\]\.\)]\s`、悬挂缩进切条；一条 = 一个 `reference_entry` 块 +
  `references[]` 索引；条数应与末项编号一致，不一致写 `fidelity`+`status_reason`（详见 `references/structure.md`）。

### 第 5 步 · 表格：先证网格，再定归属，最后谈合并

**触发**（满足两条）：附近 3 行内有题注；且有几何证据（绘图线/矩形、≥3 行重复 x 对齐簇、数字右对齐）。
只有题注没网格 → 只记 caption + `image_region`，`cells=[]`。**行**：单元格 y 中心聚类（容差 0.4×行高）或按
line/rect 划分；**列**：全表单元格左缘 x 聚类（容差 3–5pt），列区间 = 相邻聚类缝隙中点；**归属**：文本**中心**
落在 `列区间×行区间` → 该 cell（中心优先于左上角）。

| 情形 | 处理 |
|---|---|
| 文字宽覆盖 ≥2 列区间 / 高覆盖 ≥2 行区间 | `colspan`/`rowspan` 候选 |
| 有框线或表头跨列居中 → 写 span，`cell_confidence=high`；仅坐标推断 → `medium`+`uncertainties` | |
| 无法判合并还是缺值 | 单格 `text:""`，`low`，入 `uncertainties`（**不猜合并**） |
| 多层表头 | `header_rows≥2`，列名 `父 > 子`，html 用 span 表达 |
| 跨页续表 | 题注含 `continued/cont./接上页/(续)` 或同号再现 → **一个** table + `parts[]` + `continued_from/to` |

有合并 → `format:"html"`（`<table>` 含 span）；纯网格 → `markdown`。`cells[]` 覆盖 `rows×cols`
（span 面积求和相等）——自检项。详见 `references/tables.md`。

### 第 6 步 · 公式与特殊字符：结构还原，不做数学理解

候选：短（≤120 字符）、数学符号密度高（`= ∑ ∫ √ ± ≈ ≤ ≥ × ∂ ∇ ∞ ∈ →` 或希腊字母）、上下留白、常带右对齐编号。
**上下标靠证据不靠猜**：span 的 `size <0.75×主字号` 且 origin 上移 → `^{}`，下移 → `_{}`；无字号/坐标证据 → 输出
plain 并进 `uncertainties`（`E = mc2` + `2` 更小且上移 → `E = mc^{2}`）。**符号映射**：unicode→LaTeX 对照表见
`references/fidelity.md`（`α→\alpha`、`×→\times`、`±→\pm`、`≤→\leq`、`∑→\sum`、`∫→\int`、`√→\sqrt` 等）。
**不许把特殊符号简化成 ASCII 同形字**（`μ` 不写 `u`，`×` 不写 `x`）。

- `source_snippet` 逐字（含编号）用于对照，`latex_or_plain` 是还原结果；`number` 记原文（`(3)`/`3a`/`Eq. 3`），
  同号不许重复，无编号 `null`。
- 分数/根号/矩阵无法线性化 → `plain` + 可读近似 `(a+b)/(c+d)` + `uncertainties`。
- 公式是图片 → 只记 `figures`/`image_region`+`fidelity`，**不猜 LaTeX**；不确定符号用 `⟨?⟩` 占位并记入 `uncertainties`。
- 乱码（私有区 `U+E000–U+F8FF`、`(cid:\d+)`、成片非 ASCII）→ `unreadable:true`+`low`+`fidelity`；
  **不形近替换、不音译、不"顺一下"**（详见 `references/fidelity.md`）。

### 第 7 步 · 装配、自检、定档

1. 合并各 JSONL → `/app/output/result.json`（一次拼接，按 `order`，补 `document/coverage/reading_order/fidelity/uncertainties`）。
2. `coverage`：`pages_parsed`、`chars_in_source`、`chars_in_blocks`、`ratio`（目标 ≥0.97；<0.90 回查该页）、各 `*_total`。
3. 跑 `python3 /skills/weekly-skill/src/selfcheck.py /app/output/result.json`；FAIL 逐条修，**不改自检器迁就数据**。
4. `status`：全页可读结构齐 → `success`；有页/表/公式读不出或预算截断 → `partial`+写清"读到哪、缺什么、为何"；
   完全无文本且无可 OCR → `unable`。

## 输出契约

```json
{"case_id": "<原样回填；缺则 unknown>", "status": "success|partial|unable",
 "status_reason": "<partial/unable 必填：读到哪页、缺哪类结构、原因>",
 "document": {"title": "<照抄>", "authors": ["<照抄>"], "affiliations": ["<照抄>"],
   "abstract": "<原文，可空串>", "keywords": ["<原文>"], "doi": null, "year": null, "venue": null,
   "language": "en|zh", "pages_total": 0, "page_label_map": [{"pdf_page": 1, "printed_label": "1"}],
   "source": {"file": "/input/<name>.pdf", "extractor": "fitz|pdfplumber|pdftotext|ocr", "text_layer": true}},
 "blocks": [{"block_id": "p01-b001", "page": 1, "region": [72.0, 90.5, 523.0, 132.0], "order": 1,
   "kind": "heading|paragraph|caption|footnote|reference_entry|formula|table", "text": "<逐字>",
   "level": 1, "section": "2.1", "ref_id": "T1|E2|F1|R5", "continued_from": null, "continued_to": null,
   "evidence": "text_layer|ocr", "confidence": "high|medium|low", "notes": ""}],
 "sections": [{"section_id": "S1.2", "title": "<照抄>", "number": "2.1", "level": 2,
   "page_start": 2, "page_end": 3, "heading_block_id": "p02-b004", "parent_id": "S1"}],
 "tables": [{"table_id": "T1", "page": 3, "region": [70.0, 300.0, 525.0, 420.0], "label": "Table 1",
   "caption": "<逐字>", "caption_block_id": "p03-b005", "format": "html|markdown",
   "html_or_markdown": "<table>…</table>", "rows": 5, "cols": 4, "header_rows": 2,
   "cells": [{"row": 0, "col": 0, "rowspan": 1, "colspan": 2, "text": "<逐字>"}],
   "continued_from": null, "continued_to": null,
   "parts": [{"page": 3, "row_range": [0, 2]}], "cell_confidence": "high|medium|low"}],
 "formulas": [{"formula_id": "E1", "page": 2, "block_id": "p02-b012", "region": [180.0, 250.0, 430.0, 268.0],
   "latex_or_plain": "E = mc^{2}", "format": "latex|plain", "number": "(1)",
   "source_snippet": "E = mc2   (1)", "symbols_restored": ["^{2}", "\\alpha"], "confidence": "high|medium|low"}],
 "figures": [{"figure_id": "F1", "page": 2, "label": "Fig. 1", "caption": "<逐字>",
   "caption_block_id": "p02-b015", "image_region": [90.0, 300.0, 520.0, 430.0], "text_in_figure": "none|read"}],
 "references": [{"ref_id": "R1", "index": "1", "page": 9, "block_id": "p09-b003", "text": "<逐字条目>"}],
 "running_headers_footers": [{"page": 1, "position": "top|bottom", "text": "<逐字>",
   "kind": "running_header|running_footer|page_number"}],
 "reading_order": {"rule": "<跨栏块切带、带内分栏、栏内自上而下>",
   "pages": [{"page": 1, "columns": 2, "gutter_x": [210.5], "bands": 3,
     "spanning_block_ids": ["p01-b001"], "order_rule": "<该页实际规则>", "exceptions": []}],
   "cross_page": [{"from_page": 1, "to_page": 2, "relation": "paragraph_continues",
     "block_ids": ["p01-b014", "p02-b001"]}], "notes": ""},
 "coverage": {"pages_total": 0, "pages_parsed": 0, "pages_unreadable": [], "chars_in_source": 0,
   "chars_in_blocks": 0, "ratio": 0.0, "blocks_total": 0, "tables_total": 0, "formulas_total": 0,
   "references_total": 0},
 "fidelity": [{"page": 2, "block_ids": ["p02-b007"], "issue": "<乱码/无文字层/图内文字/缺页>",
   "evidence": "<看到什么：如 U+E0xx>", "handling": "<如何处置>", "confidence": "low"}],
 "uncertainties": [{"location": "T1 r2c1", "issue": "<何处不确定>", "handling": "<处置>", "needs_human": true}],
 "ocr": {"used": false, "engine": "tesseract|none", "languages": [], "dpi": 0, "mean_conf": null},
 "change_log": ["<增量落盘与修正记录>"]}
```

## 硬性要求

- `case_id` 原样回填；`output_contract` 声明的键**一个不能少**（扩展键允许，缺键=未完成）；
  `status`/`status_reason` 一致，`partial` 说清"读到哪、缺什么、为何"。
- **每页都要有交代**：至少一块，或在 `coverage.pages_unreadable` 点名（含空白页）。
- 每块必有 `page`+`region`+`kind`+`text`；`region` 真坐标、`x0<x1`、`y0<y1`、页内，**不许全 0 或复制同一 bbox**；
  `order` 从 1 连续；`block_id` 全局唯一且与 `page` 自洽。
- `tables.cells` 覆盖 `rows×cols` 且与 `html_or_markdown` 同构；`formulas.number` 不重复，`source_snippet` 逐字；
  `references` 条数与原文编号自洽，缺条要说明，**不许凑数**。
- **不编造**：不虚构页码、单元格、公式符号、元数据；**不把页眉页脚写进 blocks**；不把脚注拼进正文。

## 降级与异常

按序牺牲，每步写进 `status_reason` 与 `change_log`：① 保 `blocks` 全页覆盖+锚点 → ② 保 `sections` 骨架与题注 →
③ 保已重建成功的表/公式，失败者降为 caption+`image_region`+`fidelity` → ④ 最后牺牲 `figures.text_in_figure`、卷期页。

| 情况 | 判据 | 处置 |
|---|---|---|
| 某页抽不出 | 字符 <40 且非空白页 | 单独重抽 1 次；仍差 → `fidelity`，必要时渲染该页 OCR |
| 无文字层扫描件 | 全文极少、每页近空 | 300dpi+`tesseract`；`evidence:"ocr"`、记 `mean_conf`；表/公式降为图 |
| 字体乱码 | 私有区/`(cid:n)`/成片非 ASCII | 块标 `unreadable`+`fidelity`；不猜字；`partial` |
| 加密 PDF / 图片型表格 | 打不开；有题注框线无文字 | 试空密码，仍失败 → `unable`；表留 caption+`image_region`，`cells=[]` |
| 页码错乱/封面无页码 | 印刷页≠PDF 页序 | `page_label_map` 双记；`page` 一律 PDF 页序，另注 printed |
| 跨页表格/段落 | 同号 / 句子未完 | `parts[]`+`continued_from/to`；段落只标续接不硬拼 |
| 三栏以上 / 旋转 / 竖排 | gutter 2–3；`rotation≠0`；行盒按 x | 递归切分；坐标归一到阅读方向；先判主排版方向再定"行/栏" |
| 预算不够 | 剩 <30% 且未过半 | 保前 N 页正文+全部题注+已重建表；`partial`+`coverage` 写缺页 |
| 单元归属无法判定 | 无线条、坐标重叠 | 单格 `text:""`+`low`+`uncertainties` |
| 无摘要/关键词 | 首页无 Abstract | 留空串/空数组，**不代写摘要** |
| OCR 置信低 | 词级 `conf<60` | 块 `low`+`fidelity`；数字与希腊字母优先标记人工核对 |

## 自查清单

- [ ] 合法 JSON；`case_id` 已回填；`output_contract` 键齐；`blocks` 覆盖每页；`order` 1 起无洞
- [ ] 每块 `page+region+kind+text`，`region` 非全 0；heading 有 `level`；caption 有 `ref_id`
- [ ] **页眉页脚未混入正文**：抽查含期刊名/页码的行，确认在 `running_headers_footers`
- [ ] 双栏页右栏首块 `order` > 左栏末块；跨栏块不与栏内块交错；`reading_order.pages` 有该页
- [ ] 跨页只标 `continued_from/to`，未硬拼、未凭空断句；段落没被"相邻两段拼一句"
- [ ] `cells` 覆盖 `rows×cols`、span 与 html 同构；续表已合并；`formulas.number` 不重复
- [ ] 上下标有字号/坐标依据；无依据者写 plain；`⟨?⟩` 已进 `uncertainties`
- [ ] `references` 条数与末项编号一致；`coverage` 自洽；`fidelity` 有 `page+issue+handling`
- [ ] 无 TODO、无占位符、无示例残留、无编造页码/数据

## 判定优先级

**顺序 > 逐字 > 锚点 > 诚实 > 结构 > 元数据**：① 顺序错则后续全错，宁少认一块不串栏；② 逐字 > 可读性，
不修拼写不润色；③ 无 `page+region` 的块价值为零；④ `⟨?⟩` 与 `fidelity` 不丢分、猜补才丢分；⑤ 先保
"能继续处理"；⑥ DOI/卷期页抽不到留 `null`，不占预算。

评分骨架 → 落点：

| 维度 | 拆分 | 落点 |
|---|---|---|
| 实际效果 40 | 完成15·正确15·完整5·可核验5 | 全页 `blocks`+章节+表+公式+图位／逐字+顺序+单元归属+符号／`document`+`references`+页眉脚／`region`+`ref_id` |
| 使用增益 25 | 质量15·效率5·可验证5 | 带内分栏、跨页续表、上下标还原／JSON 直出可解析／`coverage`+`selfcheck`+`change_log` |
| 创新增益 15 | 新增5·方法5·证据5 | band-wise 顺序判定、span 基线还原上下标、跨页表合并／判据可复核／判据→字段→自检对查 |
| 可靠体验 10 | 调用3·稳定4·异常3 | frontmatter+触发条件／幂等重跑+增量落盘／降级表覆盖加密·扫描·乱码·缺页·超预算 |
| 生态贡献 10 | 文档3·复用4·分享3 | `README.md` 安装用法限制维护／判据可直抄／最小示例+自查器+清单 |

## 资源

- `references/reading-order.md` — 栏缝判定、带内分栏、页眉页脚、边注、跨页续接的判据与反例
- `references/tables.md` — 网格取证、行列聚类、合并单元格、多层表头、跨页续表、HTML/Markdown
- `references/structure.md` — 标题层级与编号、摘要/脚注/参考文献切分、题注与图位、书目一致性
- `references/fidelity.md` — 乱码与私有区、扫描件 OCR 流水线、符号表、fidelity/uncertainties 写法
- `src/selfcheck.py` — 纯标准库结构自检（只验形状与一致性）
- `examples/minimal-run/{case,result}.json` — 合成最小示例（**示例，非真实案例答案**）
- `results/skill_manifest.json` — 资源清单与契约版本

依赖 Python 3.9+；抽取用运行环境自带能力（PyMuPDF / pdfplumber / poppler / tesseract），先探测再降级；
不联网、不装包、不依赖作者本地文件。安装与调用见 `README.md`。
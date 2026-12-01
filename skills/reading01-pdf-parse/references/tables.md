# references/tables.md — 表格结构重建

> 本文件是 `SKILL.md` 第 5 步的展开。核心：**表格不是"看起来像表格的文字"，而是一个网格**。
> 先证明网格存在（几何证据），再算出行/列区间，再做单元格归属，**最后**才谈合并。
> 顺序颠倒就会把"恰好对齐的两段文字"编成一张假表格。

## 1 什么时候才算表格

**两条同时成立才进入重建**（只满足一条 → 不进 `tables[]`，最多记 caption）：

1. **题注证据**：表格上方或下方 3 行内有 `Table N` / `表 N` 形态的题注块；
2. **几何证据**（任一条）：
   - 页面绘图对象里有 2 条以上水平线 + 2 条以上竖直线，围成网格（`page.lines` / `page.rects`）；
   - 同一 y 带内 ≥3 行存在**重复的 x 对齐簇**（左缘 x 值在 3 行以上重复出现，容差 3pt）；
   - 某列全部是右对齐数字（`x1` 一致而 `x0` 不一）。

**不进表格的常见误判**：

| 误判 | 真面目 | 怎么识别 |
|---|---|---|
| 双栏正文两栏"对齐" | 两栏文字 | 中间有 gutter、无水平线、无题注 |
| 参考文献悬挂缩进 | 段落列表 | 有 `[1]` 编号、无列对齐 |
| 图内坐标轴刻度 | 图 | 落在 `image_region` 内、无文字层 |
| 公式对齐（`=` 对齐） | 公式组 | 数学符号密度高、带 `(n)` 编号 |

## 2 取证：线框优先，聚类兜底

```python
# A. 有框线：直接用矢量线算网格（最可靠）
hs = sorted({round(l["y0"], 1) for l in page.lines if abs(l["y0"] - l["y1"]) < 1})   # 水平线
vs = sorted({round(l["x0"], 1) for l in page.lines if abs(l["x0"] - l["x1"]) < 1})   # 竖直线
# B. 无框线：按单元格文本框聚类
rows_y = cluster([w["top"] for w in words], tol=0.4 * line_height)
cols_x = cluster([w["x0"]  for w in words], tol=4.0)
```

**注意**：`pdfplumber` 的 `extract_words` 已把一行切成词；`fitz` 的 `get_text("words")` 给
`x0,y0,x1,y1,word,block,line,word_no`。**不要**用 `extract_text()` 的整块文本做表格——
它丢掉列关系，正是"看起来像表格"的失败来源。

## 3 行与列的区间化

1. **行**：把所有候选单元格的 `y_center` 升序聚类（容差 = 0.4 × 行高，或直接用水平线 y 值）。
   每个行簇 = 一个行区间 `[y_top, y_bottom]`。
2. **列**：把所有候选单元格的 `x0` 升序聚类（容差 3–5pt；有竖直线时直接用线 x 值）。
   **列区间 = 相邻聚类缝隙的中点**，不是聚类本身——这样跨列文字才能落进正确的缝隙。
3. **边界外扩**：表格左/右边界取 `min(x0) - 4` / `max(x1) + 4`，避免第一个字符落在区间外。

## 4 归属：中心优先于左上角

文本块的**中心点** `((x0+x1)/2, (y0+y1)/2)` 落在 `列区间 × 行区间` 的哪一格，就归哪一格。

**为什么不用左上角**：数字列常常右对齐，左上角可能落在左邻格；用中心点两列都能正确落位。
**为什么不用重叠面积**：跨格文字（尤其居中表头）面积会平摊到两格，导致归属摇摆。

```python
def assign(box, row_bounds, col_bounds):
    cx, cy = (box["x0"] + box["x1"]) / 2, (box["y0"] + box["y1"]) / 2
    r = next((i for i, (a, b) in enumerate(row_bounds) if a <= cy < b), None)
    c = next((i for i, (a, b) in enumerate(col_bounds) if a <= cx < b), None)
    return r, c
```

## 5 合并单元格：三种证据强度

| 证据 | 判据 | 可写 span？ | `cell_confidence` |
|---|---|---|---|
| **强**：框线缺省 | 该格跨的列区间之间**没有竖线**，且格内文字宽覆盖那几列 | 是 | `high` |
| **强**：表头居中 | 表头文字水平中心 ≈ 所跨列区间的中心 | 是 | `high` |
| **中**：仅坐标推断 | 文字宽覆盖 ≥2 列区间，但无线条佐证 | 可以写，必须入 `uncertainties` | `medium` |
| **弱/无法判断** | 坐标重叠、空白格 | **不写 span**，写单格 `text:""` | `low` |

**铁律**：`span` 面积必须能从几何上解释。算不出来就**不猜**——空格写成 `text:""` 的单格，
在 `uncertainties` 里写一句"r2c3 无法判断是合并还是缺值"，比编一个 `colspan=2` 安全得多。

## 6 多层表头

`header_rows ≥ 2` 时：

- 列名写 **`父 > 子`**（如 `Band gap > Theoretical`），这样扁平消费方也能读；
- HTML 里用嵌套 `rowspan`/`colspan` 表达，而不是拆成两行文字；
- `heterogeneous` 的上下层分组边界必须与 `colspan` 一致，否则下游按列名取值会错位。

```html
<table>
  <tr><th rowspan="2">Sample</th><th colspan="2">Band gap (eV)</th></tr>
  <tr><th>Theoretical</th><th>Measured</th></tr>
  <tr><td>A1</td><td>2.30</td><td>2.31</td></tr>
</table>
```

## 7 跨页续表

**识别（任一）**：

1. 题注含 `continued`、`cont.`、`(continued)`、`接上页`、`续`、`续表`；
2. 同一个 `Table N` 在另一页再现（号相同）；
3. 下页起首行结构与上页末表同构（列数同、列名相似），且中间无正文大段。

**处置**：**一个** `tables[]` 记录，行累加，`parts[]` 记分段：

```json
{"table_id": "T2", "page": 4,
 "parts": [{"page": 4, "row_range": [0, 6]}, {"page": 5, "row_range": [7, 14]}],
 "continued_from": null, "continued_to": "T2",
 "caption": "Table 2. Sample parameters. (continued on next page)"}
```

**常见错误**：建成两个 `T2` / `T2(cont)` 记录 → 下游比对时"样本少一半"。
也**不要**把续页的表头重复当成数据行：第二段的首行若是同名列名 → 标 `header_repeated: true` 并跳过。

## 8 输出形态：HTML 与 Markdown 的取舍

| 情形 | `format` | 理由 |
|---|---|---|
| 有 `rowspan`/`colspan` | `html` | Markdown pipe 表表达不了合并 |
| 纯网格、无合并 | `markdown` | 更易读、更易 diff |
| 空间够 | 两者都给（`html_or_markdown` 放 html，另记 `markdown`） | 兼顾可读与可处理 |

Markdown 转换规则（无合并时）：首行表头 + 分隔行 `|---|`；单元格内 `|` 转义为 `\|`；
换行用 `<br>`（或 ` / `，需在 `notes` 声明）；数字保留原文精度，**不做单位换算**。

## 9 数值与符号纪律

- 数字**逐字**：`2.31` 不写成 `2.310`，`1.2 × 10^-3` 不写成 `0.0012`；
- 负号用原文的 `−`（U+2212）或 `-`，不要统一替换（会影响回指核对）；
- 单位写在 cell 里还是表头，按原文；若原文表头写 `Band gap (eV)`，cell 里就**只放数字**；
- 表内上标（如 `cm^3`）按 `fidelity.md` 规则还原，`cells[].text` 保留原文形态即可，
  但 `html_or_markdown` 里用 `<sup>` 表达；
- 读不出的格 → `text:""` + `cell_confidence:"low"` + `uncertainties`。

## 10 自检（可机械核对）

- [ ] `cells[]` 按 span 面积求和 == `rows × cols`
- [ ] 每个 `(row, col)` 恰好被一个 cell 覆盖（无重叠、无空洞）
- [ ] `rowspan/colspan ≥ 1`，且 `row + rowspan ≤ rows`、`col + colspan ≤ cols`
- [ ] `html_or_markdown` 与 `cells[]` 同构：html 的 `<tr>` 数 == `header_rows + 数据行`，
      每行 `<td>/<th>` 的 colspan 之和 == `cols`
- [ ] `continued_*` 互指一致（A→B 则 B→A）
- [ ] `caption_block_id` 指向真实存在的 caption 块
- [ ] 表内数字与原文逐字一致（抽查 3 格）
- [ ] 图片型表格已标 `cells: []` + `fidelity`，没有编造单元格
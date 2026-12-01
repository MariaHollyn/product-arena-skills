# references/fidelity.md — 保真、符号、乱码、扫描件 OCR、诚实标注

> 本文件是 `SKILL.md` 第 6 步的展开，也是**最容易被抽查**的一部分。
> 铁律：**读不出就标读不出**。`⟨?⟩` 与 `fidelity` 条目不丢分；猜补一个符号、一个页码、
> 一个单元格，被抽查到就是整份结果失信。

## 1 逐字纪律（什么能改、什么绝对不能）

**绝对不改**（改了就是失真，抽查即失分）：

- 拼写错误（原文 `recieve` → 照抄，不改 `receive`）；
- 大小写（`pH`、`eV`、`NaCl`、`D2O`）；
- 缺失词/断句（原文断了就是断的，不补）；
- `et al.` 不展开成作者列表；
- 数字与单位（`2.31` 不写 `2.310`；`10^−3` 不写 `0.001`）；
- 特殊符号（见第 2 节）。

**唯一允许的规范化**（三类，且必须记 `change_log`）：

| 操作 | 例子 | 理由 |
|---|---|---|
| 连字展开 | `ﬁ`→`fi`、`ﬂ`→`fl`、`ﬀ`→`ff`、`ﬃ`→`ffi`、`ﬄ`→`ffl` | 连字是字体产物，不是字符 |
| 删软连字符 | `U+00AD` | 不可见控制符 |
| 删零宽字符 | `U+200B` / `U+200C` / `U+200D` / `U+FEFF` | 不可见 |
| 行末连字符拼接 | `hyphen-\nation` → `hyphenation` | 排版产物；见下方例外 |

**行末连字符例外清单**（这些 `-` 是**真字符**，不能拼）：

- 前缀：`self-`、`non-`、`well-`、`pre-`、`post-`、`anti-`、`co-`、`multi-`、`semi-`；
- 化学/材料式：`p-type`、`n-type`、`α-Fe2O3`、`Li-ion`、`CO2-`；
- 人名与专名：`Jean-Pierre`、`Fourier-transform`（作专名时）；
- 数字与单位：`2-fold`、`10-fold`、`in-situ`（部分期刊固定连字符）；
- 原文下一行**大写开头**（`…photo-\nCatalysis` 极少是同一词）。

判据：去连字符后拼出的词**是否在原文其他地方出现过**；不出现且形态可疑 → **保留连字符**
并进 `uncertainties`。**宁可保留一个连字符，不要拼错一个术语。**

## 2 符号与上下标

### 2.1 上下标：用字号 + 基线，不用肉眼

`fitz` 的 `span` 给 `size`（字号）与 `origin`（基线 y，**y 向下增大**）。判定：

```python
main = median([s["size"] for s in page_spans])      # 主字号
d = span["origin"] - line_origin                    # 基线偏移
if span["size"] < 0.75 * main:
    if d < -0.8:   mark = "sup"     # 基线抬起 → 上标
    elif d > 0.8:  mark = "sub"     # 基线压低 → 下标
    else:          mark = "same"
```

**阈值理由**：`0.75×` 排除正常字号抖动；`±0.8pt` 是常见上下标位移下限（再小是噪声）。

**输出**：`latex_or_plain` 里用 `^{}` / `_{}`；多字符加花括号（`^{2+}`、`_{max}`）。
**没有字号/坐标证据时**（`pdftotext -layout` 只有平文本）：

- 能识别明显形态（`x2` 后跟大写/`10-3`）→ 输出 `plain` 形（`x2`、`10^-3`）+ 入 `uncertainties`；
- **不许**凭空补 `^{}`（把 `H2O` 写成 `H^{2}O` 是灾难）；
- `symbols_restored[]` 只记**真还原**的那些，方便评审抽验。

### 2.2 Unicode → LaTeX 对照表

| Unicode | LaTeX | Unicode | LaTeX | Unicode | LaTeX |
|---|---|---|---|---|---|
| `α β γ δ` | `\alpha \beta \gamma \delta` | `ε ζ η θ` | `\epsilon \zeta \eta \theta` | `ι κ λ μ` | `\iota \kappa \lambda \mu` |
| `ν ξ π ρ` | `\nu \xi \pi \rho` | `σ τ υ φ` | `\sigma \tau \upsilon \phi` | `χ ψ ω` | `\chi \psi \omega` |
| `Γ Δ Θ Λ` | `\Gamma \Delta \Theta \Lambda` | `Ξ Π Σ Υ` | `\Xi \Pi \Sigma \Upsilon` | `Φ Ψ Ω` | `\Phi \Psi \Omega` |
| `×` | `\times` | `·` | `\cdot` | `÷` | `\div` |
| `±` | `\pm` | `∓` | `\mp` | `≈` | `\approx` |
| `≤ ≥` | `\leq \geq` | `≠` | `\neq` | `≡` | `\equiv` |
| `∑` | `\sum` | `∏` | `\prod` | `∫` | `\int` |
| `∂` | `\partial` | `∇` | `\nabla` | `√` | `\sqrt` |
| `∞` | `\infty` | `∝` | `\propto` | `∈` | `\in` |
| `→ ⇒` | `\rightarrow \Rightarrow` | `← ⇐` | `\leftarrow \Leftarrow` | `↔` | `\leftrightarrow` |
| `°` | `^\circ` | `′ ″` | `' ''` | `Å` | `\AA` |
| `µ` | `\mu`（微米用 `\text{µm}`） | `Ω` | `\Omega`（欧姆用 `\text{Ω}`） | `−` | `-`（U+2212 负号） |

**两条禁止**：

1. **不把符号降成 ASCII 同形字**：`μ` 不写 `u`，`×` 不写 `x`，`≤` 不写 `<=`（在 `latex_or_plain` 里
   用 LaTeX；在 `text` 里保留 Unicode 原字符）；
2. **不做语义替换**：`Ω` 是欧姆还是末位符号由上下文决定，**照抄字符**，不擅自改。

### 2.3 公式

- `source_snippet` = 抽取器**逐字**输出（含编号、含压平的上下标形态），用于对照；
- `latex_or_plain` = 还原结果；`format` 明确 `latex` 还是 `plain`；
- `number` 记原文（`(3)`、`3`、`3a`、`Eq. 3`、`式(5)`）；同号不许重复，无编号 `null`；
- 分数/根号/矩阵无法线性化 → `plain` + 可读近似（`(a+b)/(c+d)`、`sqrt(x)`）+ `uncertainties`；
- 公式是**图片**（无文字层）→ 只记 `figures`/`image_region` + `fidelity`，**不猜 LaTeX**；
- 不确定符号用 `⟨?⟩` 占位：`k = A e^{-E_{⟨?⟩}/RT}`，并在 `uncertainties` 写明"下标不可辨"。

## 3 乱码识别与处置

**三类乱码信号**（任一命中即判）：  

| 信号 | 检测 | 例子 |
|---|---|---|
| 私有区字符 | `0xE000 <= ord(ch) <= 0xF8FF` | `\ue0a1\ue0a2`（Type3/CID 字体） |
| CID 未映射 | `(cid:\d+)` 字面 | `(cid:123)` |
| 成片非 ASCII | 英文文档中非 ASCII 字符占比 >30% | `ÐÙÑØ×` |

**处置**：该块 `unreadable: true`、`confidence: "low"`，进 `fidelity`（写清 `page`、`block_ids`、
`evidence` = 见到的字符、`handling`）。**`status` 视比例降为 `partial`**（整页乱码 → partial）。

**绝对禁止**：  
- 形近替换（`l`↔`1`、`O`↔`0`、`rn`↔`m`）；  
- 音译/意译"猜一下"；  
- 用 LLM 常识"顺"成通顺句子 —— 这是**编造**，比留乱码严重得多。

## 4 扫描件与 OCR 流水线

### 4.1 判定：真的没有文字层吗

```python
chars = sum(len(p.get_text("text").strip()) for p in doc)
if chars / doc.page_count < 40:      # 平均每页 <40 字符
    scanned = True
```

注意**混合件**：正文有文字层但**图/表是扫描图**（很常见）→ 不要整本 OCR，只对图区做。
判据：该页文字覆盖的 bbox 面积 < 页面面积 30%，且页面有大 image block。

### 4.2 预处理（按收益排序）

| 步骤 | 参数 | 收益 |
|---|---|---|
| 渲染 | `page.get_pixmap(dpi=300)` | 低于 200dpi 时 OCR 错误率陡增 |
| 灰度化 | `PIL` `.convert("L")` | 去掉彩色噪点 |
| 二值化 | Otsu（`PIL` 无内置则固定 160–190） | 提升对比度 |
| 去噪 | 中值滤波 3×3 | 去椒盐点 |
| 纠斜 | `deskew`（±2°内）| 扫描歪页必需 |
| 版面切分 | 按 `image_region` 或水平投影切区块 | 避免跨栏文字被读成一行 |

**不要**过度锐化/超分——会放大 JPEG 伪影，识别率反而下降。

### 4.3 识别

```bash
tesseract page.png out -l eng+chi_sim --psm 6 -c preserve_interword_spaces=1 tsv
```

- `--psm 6`（统一文本块）适合正文栏；表格区用 `--psm 4`（单列可变尺寸）或 `--psm 11`（稀疏）；
- 一定要 `tsv`：拿到每个词的 `conf`、`bbox`——**没有 conf 就没有后处理依据**；
- 语言包按文档语言选（`eng`、`chi_sim`、`fra`、`deu`…）；装不上就只跑 `eng` 并在 `fidelity` 声明。

### 4.4 后处理与校验

1. **conf 阈值**：词级 `conf < 60` → 该块 `confidence:"low"`；`< 30` → 该词标 `⟨?⟩`；
2. **词典校验**：英文用高频词表（内置几百词即可）——连续 3 个词不在表内 → 该行可疑；
3. **数字/单位专项**：`\d+(\.\d+)?\s?(eV|nm|µm|K|MPa|%|℃|mol)` 模式，OCR 常把 `1` 读成 `l`、
   `0` 读成 `O`——**数字必须逐位核对**（可用"同页其他位置同一数字形态"交叉验证）；
4. **希腊字母专项**：`α`↔`a`、`β`↔`B`、`γ`↔`y`、`μ`↔`u`——检测到公式上下文时优先希腊读法；
5. **版面回填**：把词 bbox 按 `reading-order.md` 的带内分栏重排，**不要**直接用 tesseract 的
   输出顺序（它是按图像扫描顺序，跨栏会串）。

### 4.5 如实标注

`ocr` 字段：

```json
{"used": true, "engine": "tesseract 5.x", "languages": ["eng"],
 "dpi": 300, "pages": [3, 4], "mean_conf": 82.4,
 "postprocess": ["deskew", "otsu", "conf<60 flagged", "digit cross-check"]}
```

**必须同时**在 `fidelity` 里给**具体**条目：

```json
{"page": 3, "block_ids": ["p03-b002"],
 "issue": "无文字层，整页 OCR 识别",
 "evidence": "抽取字符数 0；页面 image block 占 92% 面积",
 "handling": "300dpi + tesseract eng+chi_sim，psm 6；conf<60 词已标 low；表体为图未识别",
 "confidence": "low"}
```

只有 `ocr.used: true` 而没有 `fidelity` 条目的报告是不可信的 —— 评审要看"哪一页、为什么、怎么处理"。

## 5 `fidelity` 与 `uncertainties` 的写法

**`fidelity[]` = 客观读不出**（机器层面），**`uncertainties[]` = 判断不确定**（需要人确认）。
两者不能混：把"我不确定这是不是 2.31"写进 `fidelity` 是错的（那是可读的，只是判读有疑）。

| 字段 | `fidelity` | `uncertainties` |
|---|---|---|
| 定位 | `page` + `block_ids` | `location`（`T1 r2c1`、`p4¶2`、`E3`） |
| 问题 | `issue`（乱码/无文字层/图内文字/缺页/OCR低置信） | `issue`（判读歧义、层级不清、归属可疑） |
| 证据 | `evidence`（**看到什么**：字符、坐标、面积比） | `handling` 里说明依据 |
| 处置 | `handling`（做了/没做什么） | `handling` + `needs_human` |
| 置信 | `confidence`（通常 `low`） | `needs_human: true/false` |

**合格条目 vs 不合格条目**：

| 不合格 | 为什么 | 合格 |
|---|---|---|
| `"issue": "表格可能有问题"` | 无定位无证据 | `"issue": "T1 r3 三列数值无法判断列归属"` + `evidence` + `handling` |
| `"handling": "已尽力"` | 不可复核 | `"handling": "按 x0 聚类判定，未写 colspan，单格置空"` |
| `"confidence": "medium"` 却无依据 | 无区分度 | 写清是"有框线（high）"还是"仅坐标（medium）" |
| 整份只有 1 条 `fidelity` | 不可信（真 PDF 几乎必有） | 每类问题至少 1 条，页页有交代 |

**数量指引**：一份 10 页论文，`fidelity` 通常 2–8 条、`uncertainties` 3–12 条。**0 条**通常意味着
要么材料异常干净（少见），要么**没认真查**（多见）。

## 6 何时 `status=partial` / `unable`

| 状态 | 条件 |
|---|---|
| `success` | 全部页可读；`blocks` 全页覆盖；表/公式/文献结构齐；`fidelity` 只有零星条目 |
| `partial` | 有页无法解析 **或** 有表/公式降级 **或** 预算截断（未覆盖全部页）**或** 乱码页占比 >0 |
| `unable` | 文件打不开（加密且空密码失败）**或** 全文无可用文本且 OCR 不可用 |

`status_reason` 写**三件事**：读到哪（`p1–p8 共 12 页`）、缺什么（`p9–p12 未解析；T3 表体为图`）、
为何（`预算耗尽` / `无文字层且 tesseract 不可用`）。**不要**只写"部分完成"。
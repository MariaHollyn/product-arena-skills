# 九项保留元素：判据与典型陷阱

翻译最容易"顺手弄丢"的不是生词，而是**关系与限定**。本文件给出九项检查的
逐项判据、可操作自查法与高频陷阱。译完全文后**一次性**过一遍，不要边译边纠结。

## 总原则

> 能逐字保留的，一律逐字保留；能保留结构的，不重排；必须重排的，
> 在 `basis` 里写明重排了什么。

## 一、numbers（数值）

| 判据 | 陷阱 |
|---|---|
| 数值串逐字相同，含小数位、有效数字、范围、置信区间 | `1.2×10⁻³` 被写"约 0.0012" |
| 科学计数法不改写法（`1.2 × 10^-3` 可换排版但底数指数不变） | 指数符号丢负号 |
| 统计写法保留：`p < 0.05`、`95% CI 1.2–3.4`、`n = 32`、`mean ± SD` | `p<0.05` 被译成"显著（P 小于 0.05）"并丢符号 |
| 百分比不换算成小数 | `18.4%` → 0.184 |

自查：把原文所有数值正则抽出成列表，逐条在译文对应段检索同值。

## 二、units（单位）

| 判据 | 陷阱 |
|---|---|
| 单位符号不改写：`mL`、`mg·L⁻¹`、`h`、`°C`、`kV`、`nm`、`mol%` | `mg·L⁻¹` 改 `mg/L`（除非全篇统一且 `note` 说明） |
| 不换算量级：`50 mL` 不得写 `0.05 L`；`1 h` 不得写 `60 min` | "为读者方便"换算 |
| 单位与数值的间距、中间点写法全篇一致 | 混用 `mg/L` 与 `mg L⁻¹` |
| 温度保留单位与条件：`25 °C`、`room temperature (RT)` | `at 25 °C` 被弱化成"常温下" |

## 三、formulas（公式）

| 判据 | 陷阱 |
|---|---|
| `$...$` / `\begin{equation}` / `\begin{align}` 原样保留 | 把 `E_g` 译成"带隙 Eg"并丢下标 |
| 变量、希腊字母、上下标、运算符不改字形 | `ΔG‡` 的 `‡` 丢 |
| 公式编号 `(4)` / `Eq. (4)` 不改 | 重排编号导致正文引用错位 |
| 公式内文字（如 `\text{for } x>0`）可译但结构不变 | 把整个公式"解释"掉 |

**处置**：含公式的段落 `basis` 用 `formula-kept`，并在译文里用同样定界符保留公式块。

## 四、citations（引文标记）

| 判据 | 陷阱 |
|---|---|
| 编号引文 `[12]`、`[12–14]`、`[12,15]` 编号与范围不变 | 合并/重排编号 |
| 作者-年份 `(Smith et al., 2020)` 作者名与年份不变 | 译成"（Smith 等，2020）"（可接受，但全篇必须统一） |
| 上标数字 `^{12}` 保留 | 丢上标变正文数字 |
| 引文位置（紧跟哪个论断）不变 | 引文漂到相邻句 |

## 五、negation（否定）

| 判据 | 陷阱 |
|---|---|
| `not` / `no` / `never` / `none` / `neither` / `fail to` 译出否定 | `did not inhibit` → "抑制"（否定消失，结论反转） |
| 部分否定保留范围：`not all`、`not necessarily`、`no significant difference` | `not all` → "所有都不" |
| 双重否定保留双重 | `not uncommon` → "不罕见"，不许简化成"常见" |
| 中文否定词位置与辖域一致 | "并非所有 A 都是 B" 不许写成"所有 A 都不是 B" |

## 六、quantifiers（量词）

| 判据 | 陷阱 |
|---|---|
| `all / most / some / few / several / none` 量级不变 | `most` → "所有" |
| 界限词保留：`at least`、`at most`、`up to`、`only`、`approximately`、`~` | `up to 90%` → "90%"（上限变确值） |
| `only` 的辖域不变 | `only in acidic media` → "在酸性介质中"（限定丢失） |
| 样本量词：`n = 3 independent experiments` 保留 | 泛化成"多次实验" |

## 七、hedges（情态强度）

| 原文 | 强度 | 允许译法 | 禁止译法 |
|---|---|---|---|
| `may / might / could` | 弱 | 可能、或许、有望 | 会、能够、证明 |
| `suggest / indicate / appear to` | 弱-中 | 提示、表明（"表明"偏强，慎用）、似乎 | 证明、证实、说明必然 |
| `consistent with / in line with` | 中 | 与……一致、符合 | 由……导致 |
| `likely / probably` | 中 | 很可能、大概率 | 一定、必然 |
| `demonstrate / confirm / establish` | 强 | 证实、确认、确立 | 可能、提示（削弱） |
| `show` | 中-强 | 显示、表明 | 暗示 |

**铁律**：强度只能**同级平移**，不许升降。拿不准就用较弱的译法并在
`uncertainties` 记录——削弱比加强安全，但两者都算违规，都要标。

## 八、figure_table_refs（图表指向）

| 判据 | 陷阱 |
|---|---|
| `Fig. 3` / `Figure 3` / `图 3` / `Table 2` 编号等于原文编号 | 按译文出现顺序重编号 |
| `Eq. (4)`、`Section 3.2`、`Scheme 1` 指向不变 | 章节号随译文结构变化 |
| 图表标题内的编号与正文引用编号一致 | caption 写"图 1"而正文引"Fig. 1"对不上（应统一） |
| 补充材料 `Fig. S3` / `Table S1` 的 `S` 不丢 | 写成"图 3" |

## 九、relation（因果与让步）

| 判据 | 陷阱 |
|---|---|
| `because / since / due to / as a result` 译成因果 | 相关升因果：`associated with` → "导致" |
| `therefore / thus / hence / consequently` 保留推论方向 | 并列句加"因此" |
| `although / while / whereas / despite` 保留让步/对照 | 让步变并列或因果 |
| `if / unless / provided that / in the case of` 保留条件与例外 | `unless` → "如果"（例外丢失） |
| 因果方向（A 导致 B 而非反之）不变 | 主客颠倒 |

**高危句式**：`X was associated with Y`（相关）、`X resulted in Y`（因果）、
`X correlated with Y`（相关）、`X led to Y`（因果）。四者不可互换。

## 交付判定

- 九项全部 `pass` 才可 `status=success`。
- 任一项 `fail` → **回退该段译文重译**；重译后仍 `fail` 的，
  该段 `confidence=low` + 入 `uncertainties` + `status=partial`。
- 未核项（时间不够）填 `"unchecked"`，`status_reason` 写明哪些项未核——
  不许把未核伪装成 `pass`。
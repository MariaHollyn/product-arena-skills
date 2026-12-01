---
name: bilingual-paper-translator
description: >
  Translate a real research paper into a verifiable paragraph-aligned bilingual
  result: one source paragraph maps to exactly one translation, carrying a source
  anchor (page/column/paragraph) and a stated rendering basis. Enforces a frozen
  terminology ledger by a full-text back-sweep, audits paragraph completeness
  across pages, columns and chapter boundaries, and checks that numbers, units,
  formulas, citation markers, negation, quantifiers, hedges and figure/table
  numbering survive translation. Use for paper / manuscript / thesis /
  supplementary-material translation that must be checkable. Do NOT use for
  abstract-only summarization, content Q&A, or polishing without translation.
license: MIT
version: 1.0.0
---

# 文献翻译（段落对齐双语稿）

把一篇真实论文译成**可核验的段落级双语稿**：术语全篇同一译法、段落与原文 1:1、
关系（指代/否定/限定/因果/数值/公式/引文）不错位、每段都能指回原段并说明译法依据。

四条纪律：**术语锁定**（先冻结、后回扫）·**段落不漏**（先建台账、再填译文）·
**关系守恒**（数值/单位/公式/引文/否定/量词/强度不动）·**可核验**（锚点+依据+存疑标注）。

> 本 Skill 是流程规范，不替你翻译。译文由你按规则逐段产出；`src/selfcheck.py`
> 只在交付前做结构自检，不生成任何译文。

## 预算纪律（先读这条）

评测预算：**900 秒、64 次模型请求、每次响应 16384 tokens**（含推理）。三个案例各跑三次。

- **主产物优先**：`paragraphs` 数组就是主产物。先把全部段落译文写完整，再补术语表、
  保留元素检查、不确定项。任何情况下不得为补检查而让 `paragraphs` 残缺。
- **一遍成稿**：通读材料建台账 → 冻结术语 → 逐段一次性译完 → 只做**一遍**回扫核验。
  不要反复重译同一段；重译一次的成本 ≈ 多译一整节。
- **不建流水线**：不要为"核验"另写翻译脚本、不要调用外部翻译服务、不要生成中间报告。
  这些消耗的正是译文本身的预算。`src/selfcheck.py` 只在确认有余量时跑一次。
- **不译不必要的东西**：公式、参考文献条目、代码块原样保留，只处理外围叙述；
  不要为图表配说明、不要补背景知识。省下的预算用来多译 1–2 段正文。
- **长文分批落盘**：材料超长时按章节分批写入 `/app/output/result.json`
  （先以 `status=partial` 存档已译段），再继续；宁可交出前 N 段完整稿，也不要超时全空。
  超时 = 未完成，比 partial 扣分更重。

## 何时使用 / 不用

**用**：论文/稿件/学位论文/补充材料的中英互译；要求"双语对照、段落对齐"；
要求术语统一、公式与引文不改、译文可回溯原文；要求"标出不确定处"的翻译。

**不用**：只要摘要或要点总结（用结构化笔记类 Skill）；纯内容问答；
只要求润色或改写而不换语言（用润色类 Skill）；要求改写观点而非翻译。

**易混**：任务是"读论文并回答/总结"时不要整篇翻译——先看 `task.md` 的动词与
`output_contract` 的字段，字段里没有双语段落数组就不是本任务。

## 流程

### 第 0 步 · 读材料与字段适配

1. 读 `/input/task.md`：确认**目标语言**、翻译范围（全篇 / 指定章节）、
   是否要求保留原文栏。`task.md` 是任务说明，**不是待译正文**。
2. 读 `/input/case.json`：取 `case_id` 与 `output_contract`。材料字段名不固定，
   依次试 `paper` / `paper_pdf` / `pdf` / `path` / `text` / `source_text` /
   `content` / `paragraphs` / `sections` / `files`；材料目录用
   `glob` / 列目录找 `.pdf` / `.txt` / `.md` / `.docx`。
3. **有 PDF 就读真实 PDF**：按页取文本、还原**双栏阅读顺序**、区分正文/脚注/
   图表标题/页眉页脚。不许从文件名、标题或领域标签推断内容——读到的才算事实。
4. **字段适配**：`output_contract` 声明的键**必须全部出现**在结果里。把本文契约的
   角色映射到你实际读到的键名（见下表），名字不一致时以 `output_contract` 为准，
   本文的角色名只作为内部约定。

| 角色 | `output_contract` 里可能出现的键名 |
|---|---|
| 段落数组 | `paragraphs` / `bilingual` / `translation` / `aligned_paragraphs` / `segments` |
| 术语表 | `terminology` / `glossary` / `term_table` / `terms` |
| 保留元素检查 | `preserved_check` / `preservation` / `checks` / `conservation_check` |
| 不确定项 | `uncertainties` / `open_questions` / `flags` / `notes_pending` |
| 覆盖统计 | `coverage` / `stats` / `completeness` |

`case_id` 原样回填；`status` 取 `success` / `partial` / `unable`。

### 第 1 步 · 建段落台账（**先做这一步，它决定 completeness 得分**）

逐页扫描，登记**每一个**逻辑段落，给稳定 id 与锚点：

| 条目 | id | `source_anchor` | 说明 |
|---|---|---|---|
| 章节标题 | `P0001` | `p1¶1` | 标题也要译，`role: heading` |
| 正文段 | `P0002` | `p1c2¶2` | 页/栏/段序；单栏可省 `c` |
| 图表标题 | `P0007` | `p2c1¶4` | `role: caption`，编号数字不改 |
| 脚注 | `P0008` | `p2¶7` | `role: footnote`，紧邻正文段之后 |
| 参考文献条目 | `P0031` | `p9c1¶2` | `role: reference`，原样保留不译 |

规则：

- **段落数即契约**：`paragraphs` 长度 = 台账条目数；`coverage.source_paragraphs`
  必须等于它，`missing` / `duplicated` 必须为空数组（有值说明没做完）。
- **接缝合并**：跨页/跨栏把一句话切断时，合成**一个**逻辑段，锚点写
  `p3c2¶4+p4c1¶1`，`basis` 注明「跨栏续接」。跨**章**不合并——章节是结构边界。
- **不擅自切段**：原文一段就是一整段译文；原文段内的编号列表、缩进列表保留。
- 页眉、页脚、页码、期刊页脚信息登记为 `role: boilerplate`，`translation`
  留空并注 `未译（版式信息）`，不要塞进正文。

### 第 2 步 · 冻结术语表（**译正文之前**）

通读一遍，抽取并**锁定唯一译法**（字段与判据见 `references/term-ledger.md`）：

1. **领域术语**：学科专有名词，记首现锚点。
2. **缩写与全称**：首现处译成 `中文全称（缩写）`；后文只用缩写或统一写法。
3. **变量/符号**：`T`、`R²`、`k_B`、希腊字母等**不译不改字形**。
4. **仪器/方法/软件名**：`XRD`、`DFT`、`UV-Vis` 保留原文写法，首现可括注中文。
5. **跨区同词**：同一术语在标题、摘要、正文、图表标题、结论里的写法必须一致。

**冲突裁决**：以原文**多数派用法**为 `final`，在 `note` 写
`"原文 p5 另有 X，已按多数统一"`，并把该裁决**同时列入 `uncertainties`**。
术语表**不得为空**；即便原文用词高度一致，也要登记覆盖全篇重复出现名词性术语的
完整集合（标题/摘要/正文/图表标题/结论中重复出现的那些）。

### 第 3 步 · 逐段翻译

**按台账顺序填 `paragraphs`，一段一条，不跳段、不并段。** 每条必须四件齐备：
原文 `source`（**逐字照抄，不许"整理"或改写**）、译文 `translation`、
锚点 `source_anchor`、译法依据 `basis`。

`basis` 用**编码 + 一句人话**（编码表见 `references/translation-basis.md`）：

| 编码 | 含义 | 何时用 |
|---|---|---|
| `literal` | 结构直译 | 普通陈述句 |
| `term-locked` | 采用术语表锁定译法 | 命中术语表的词 |
| `reordered` | 语序/重心重排（中英信息结构差异） | 长定语、被动、插入语 |
| `sentence-split` / `sentence-merge` | 句界调整 | 中文短句化 / 英文合句，须写明合了哪几句 |
| `formula-kept` | 公式原样保留 | 含公式的段落 |
| `caption-kept-number` | 图表标题译、编号保留 | 图表标题 |
| `joined-across` | 跨页/跨栏续接 | 接缝段 |
| `flagged` | 存疑，译法待人工确认 | 指代不明、术语无定译 |

**禁止**（这些直接扣"正确性"与"可核验"）：

- 加原文没有的内容：背景补充、译者评论、"作者认为"式引申。
- 丢限定条件：`in vitro` / `at 25 °C` / `for n = 3` / `under nitrogen` / `only when`。
- 升强度：`may / might / could / suggest / indicate` → 不得译成"会/证明/必然导致"。
- 降强度或反向：`demonstrate / confirm` 不得弱化成"可能"。
- 把否定译丢：`did not inhibit`、`no significant difference`、`not all`。
- 单位换算或改写：`50 mL` 不得变 `0.05 L`；`mg·L⁻¹` 不得改 `mg/L`（除格式统一且须标注）。
- 重排引文编号、图表编号；把 `Fig. 3` 译成"图 2"。
- 把 `source` 栏写成"大意"——`source` 必须能逐字对回原文。

### 第 4 步 · 保留元素对齐（一次 diff，不要边译边纠结）

译完后对**全文**做一遍抽取-比对（逐项判据与陷阱见 `references/preserved-elements.md`）。
检查项固定为下表九项，全部写入 `preserved_check`，每项 `pass` / `fail`：

| 检查项 | 比对对象 | 典型错法 |
|---|---|---|
| `numbers` | 数值逐字（含 `1.2×10⁻³`、`95% CI`、`p < 0.05`、`n = 32`） | 四舍五入、"约"化 |
| `units` | mL / mg·L⁻¹ / h / °C / kV | 换算、漏斜杠 |
| `formulas` | `$...$`、`\begin{equation}`、行内符号、公式编号 | 把符号译成中文、缺项 |
| `citations` | `[12]`、`(Smith et al., 2020)`、上标数字 | 重排编号、漏引 |
| `negation` | `not / no / never / none / 未 / 无 / 不`，含部分否定 `not all` | 否定消失或加倍 |
| `quantifiers` | `all / most / some / few / at least / up to / only / approximately` | 量级漂移 |
| `hedges` | `may / likely / suggest / appear to / consistent with` | 强度升降 |
| `figure_table_refs` | `Fig. 3`、`Table 2`、`图 3`、`Eq. (4)` | 编号错位、重编号 |
| `relation` | because / thus / therefore / although / while / whereas 的因果与让步方向 | 相关升因果、让步变并列 |

有 `fail` 必须**回退该段译文并重译**，不得带着 `fail` 交付；确实无法修复的，
把该段 `confidence` 降为 `low` 并在 `uncertainties` 写明。

### 第 5 步 · 术语回扫 + 段落实查（**一遍，不重来**）

- **术语回扫**：对术语表每一条，在**全部** `translation` 中检索 `final` 与三类漂移
  （旧译法、同义词、缩写未展开）。发现漂移 → 统一到 `final` 并在该条 `note` 记
  `"回扫修正 N 处"`。`unified=false` 只允许用于"原文本身前后不一致且已列入
  `uncertainties`"的情形。
- **段落实查**：id 连续无重复；`paragraphs` 长度 = 台账条目数；抽查 3 段
  `source` 与原文逐字一致；接缝段两侧内容都在。
- **关系抽查**：随机取 3 个含数值/否定/引文的段落，反向核对——只看译文，
  是否仍表达原文那句的**全部约束**。

### 第 6 步 · 产出

写 `/app/output/result.json`。顺序：先 `status` / `status_reason` → 再 `paragraphs`
（完整）→ 再 `terminology` / `preserved_check` / `coverage` / `uncertainties`。
写完如仍有余量，跑一次 `python3 src/selfcheck.py /app/output/result.json` 做结构自检
（只查字段与数组形状，不改内容）。

## 输出契约

```json
{
  "case_id": "<原样回填；无则 unknown>",
  "status": "<success|partial|unable>",
  "status_reason": "<partial/unable 必填：做到哪、卡在哪、还剩什么>",
  "language_pair": {"source": "<en|zh|fr|...>", "target": "<zh|en|...>"},
  "coverage": {
    "source_paragraphs": 0,
    "translated_paragraphs": 0,
    "missing": [],
    "duplicated": [],
    "joined_across_pages": 0,
    "skipped": []
  },
  "terminology": [
    {"term": "<原文写法>", "final": "<统一译法>", "first_at": "<p1c2¶1>",
     "unified": true, "note": "<冲突裁决或回扫修正说明>"}
  ],
  "paragraphs": [
    {"id": "P0001", "role": "<heading|body|caption|footnote|reference|boilerplate>",
     "source_anchor": "<p1c2¶2 或 p3c2¶4+p4c1¶1>",
     "source": "<原文逐字>",
     "translation": "<译文>",
     "basis": "<编码：一句依据>",
     "terms_used": ["<术语表中命中的 term>"],
     "confidence": "<high|medium|low>"}
  ],
  "preserved_check": {
    "numbers": "pass", "units": "pass", "formulas": "pass", "citations": "pass",
    "negation": "pass", "quantifiers": "pass", "hedges": "pass",
    "figure_table_refs": "pass", "relation": "pass"
  },
  "uncertainties": [
    {"location": "<p4¶2>", "issue": "<指代 this 指向前句哪个名词不唯一>",
     "handling": "<按最近先行词译为 X>", "needs_human": true}
  ]
}
```

**硬性要求**：

- `paragraphs` **逐段覆盖**台账，段数与锚点 1:1；不许省略"简单段"。
- 每条 `source` 是**原文逐字**，不是大意；`translation` 是可直接使用的完整译文。
- 每条都有 `source_anchor` 与 `basis`；写不出依据的段落 = 没译明白，必须重译或标 `flagged`。
- `terminology` 非空，每条有 `unified`；`preserved_check` 九项齐全，逐项 `pass`/`fail`。
- `uncertainties` 每项要**可定位**（锚点）并写清处理方式；空数组也可以，但**不能**
  用空数组掩盖没把握的地方。
- 一切内容以 `/input` 里的真实材料为准；**不补造数据、不虚构图表、不假装读到了没读到的内容**。

## 降级与异常

按此顺序牺牲，**每一步都写进 `status_reason`**：

1. 先保证已译段落**成段完整**（有原文/译文/锚点/依据），再停止。
2. 保留元素检查表可以只写已核部分，未核项填 `"unchecked"` 并在 `status_reason` 说明。
3. 术语表可缩短（只留已在译文中出现的术语），但不许为空。
4. 只有确实读不出材料内容时才 `status=unable`。

| 情况 | 处置 |
|---|---|
| PDF 无文本层（扫描件） | 逐页看图像区域只能确认版式时：`status=partial`，只译有把握的段落，其余 `confidence=low`，不猜写 |
| 双栏/三栏混排 | 按栏内阅读顺序还原；跨栏续接合并为一段，`basis: joined-across` |
| 公式与正文混排 | 公式块原样保留（`formula-kept`），只译外围叙述；变量符号不改字形 |
| 图表标题与正文交叠 | 标题单独成条 `role: caption`；编号数字必须等于原文编号 |
| 术语无通行译法 | 采用描述性译法 + 括注原文，`confidence=medium`，进 `uncertainties` |
| 术语表内部冲突 | 多数派统一，冲突点进 `uncertainties`，`note` 写依据 |
| 原文本身前后不一致（如两种拼写） | 不擅自"修正"原文；`source` 照抄，`uncertainties` 记录 |
| 材料只有摘要/部分章节 | 只译可见部分，`coverage.missing` 写清缺哪些章节，`status=partial` |
| 目标语言不明 | 依 `task.md` 判；仍不明则按中英互译的常见方向（英文原文→中文）并在 `status_reason` 声明 |
| 指代不明（this/it 指向不唯一） | 保留模糊译法（"该结果/这一现象"）+ `uncertainties`，**不要替作者选定** |
| 判断不了某个词怎么译 | 保留原文并括注，`confidence=low`，进 `uncertainties`；宁可标注不可硬译 |

## 自查清单（交付前逐项确认）

- [ ] `result.json` 存在，`output_contract` 声明的键**全部**出现，`case_id` 已回填
- [ ] `paragraphs` 条目数 = 台账段数，`coverage.missing` / `duplicated` 为空
- [ ] 每条有 `id` / `role` / `source_anchor` / `source` / `translation` / `basis`
- [ ] `source` 为原文逐字，不是概述
- [ ] `terminology` 非空，每条有 `final` / `first_at` / `unified`，全篇同一译法
- [ ] 已做术语回扫，漂移处已修正或已入 `uncertainties`
- [ ] `preserved_check` 九项齐全，无未解释的 `fail`
- [ ] 数值、单位、公式、引文编号、图表编号逐字未变
- [ ] 否定与量词、情态强度与原文一致
- [ ] 跨页/跨栏接缝段已合并并标注，没有半句或重句
- [ ] 不确定处已定位并写明处理方式，没有假装确定
- [ ] 没有补造原文没有的事实、数据或图表

## 判定优先级

冲突时按此顺序取舍，上位压倒下位：

1. **不漏段**：宁可某段译得平淡，也不能漏、重、错序（completeness 是一票否决项）
2. **关系守恒**：数值/单位/公式/引文/否定/限定/强度 > 译文通顺
3. **术语一致**：全篇一个译法 > 每段各自更"贴切"
4. **可核验**：有依据、有锚点的译文 > 无依据的漂亮译文
5. **译笔**：学术中文的简洁与专业性，最后才考虑

**存疑必标，优于硬译蒙对。** 一段 `confidence=low` + 诚实的不确定说明，
比一段看起来流畅但把限定条件译丢的译文得分更高。

## 资源

`SKILL.md`（本文件）· `references/` 四份规则：

- `references/term-ledger.md` — 术语台账字段、抽取与冲突裁决、回扫流程
- `references/anchoring.md` — 锚点规范、跨页/跨栏/跨章接缝、段落台账与切分
- `references/preserved-elements.md` — 九项保留元素的判据与典型陷阱
- `references/translation-basis.md` — `basis` 编码表、不确定分级与核验模板

`examples/minimal-run/` 最小调用示例（合成材料，标注为示意，非真实案例）·
`src/selfcheck.py` 结构自检（纯标准库，只验形状不生成内容）·
`results/skill_manifest.json` 资源清单。

依赖 Python 3.9+（仅标准库）；PDF 解析用运行环境自带工具，不引入第三方包。
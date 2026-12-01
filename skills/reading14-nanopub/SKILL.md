---
name: nanopub-assertionizer
description: >
  Decompose a scientific paper's conclusions into atomic, individually
  verifiable assertions, bind each assertion to its minimal sufficient evidence
  snippet with an identifiable source location, keep the full provenance chain
  assertion -> evidence -> paper -> authors -> year -> version, and export a
  machine-parsable nanopublication-style structure (assertion / provenance /
  publication-info) with a per-check quality report. Use for research-claim
  extraction, evidence reuse, claim-evidence datasets, and nanopublication
  drafting. Do NOT use to summarize a paper, to write a literature review, or
  to generate claims that the paper does not state.
license: MIT
version: 1.0.0
---

# 科研断言原子化（Nanopublication）

**一句话**：把论文结论拆成**一条条可独立判断真假的断言**，每条绑定**最小充分证据片段**
与来源位置，导出**下游可直接解析**的三段式结构，并把拆不动、证不着的地方诚实标注。

四条纪律：**一断言一命题**（可判真假、不含并列与转折）、**证据最小充分**
（能支撑即可，不整段搬运）、**链路可回溯**（断言→证据→论文→作者→年→版本）、
**结构可解析**（字段与受控词表固定，无需人工清洗）。

> 本 Skill 是流程规范。断言拆解与证据绑定由你按规则逐条执行；
> `src/selfcheck.py` 只做结构自检，**绝不生成断言或证据内容**。

## 预算纪律（先读这条）

评测预算：**900 秒、64 次模型请求、每次响应 16384 tokens（含推理）**。

- **主产物优先**：完整 `assertions` 数组 + `evidence` 数组是核心。
  任何情况下不许为了补全 `quality_report` 而让断言残缺。
- **两遍成型**：第一遍只给每条断言定位证据（记 snippet 起止，不写长解释）；
  第二遍一次性写出全部结构。**不要反复重写断言文本**。
- **不要自建流水线**：不要为「抽取」写脚本、跑正则、生成中间文件。
  预算是用来读原文与判定断言的，不是用来造工具的。
- **条数纪律**：断言条数按结论密度定，一般 **8–30 条**；宁可少而准，
  不要为凑数把一句话拆成无信息碎片。`20 条`左右是题面点名的样例规模。
- 输入过长时按「降级与异常」处理，**不要硬撑到超时**——超时按未完成计。

## 何时使用 / 不用

**用**：把论文结论/摘要/结果段拆成可验证断言；为断言找最小证据片段；
生成断言—证据数据集；起草 nanopublication；复用他人结论时核对证据强度。

**不用**：写文献综述或摘要（那是摘要任务，不是断言化）；翻译；
给没有原文的论文「推断」结论；把综述性转述当原始断言。

**易混**：用户只说「总结这篇论文」时不要套本流程——**总结 ≠ 拆断言**。
断言必须能在原文中找到对应句子或明确推出，**原文没说的一律不产**。

## 流程（按序执行，不跳步）

### 第 0 步 · 清点输入与边界

读 `/input/case.json` 与 `/input/task.md`，确认并记录：

1. **论文文本字段**：依次试 `paper` / `text` / `paper_text` / `fulltext` /
   `content` / `sections` / 段落数组；可能是 Markdown、纯文本或 JSON 章节树。
   记录 `source_format`（`markdown` / `plain` / `jats` / `json`）。
2. **来源元数据**：`doi` / `title` / `authors` / `year` / `journal` /
   `version` / `license` / `source_url`。**只回填输入里真实存在的值**，
   缺的写 `null`（不是空字符串），并在 `uncertainties` 说明。
3. **`output_contract`**：以它为准；本文契约是默认超集，契约键必须全部出现。
4. **位置体系**：输入给的是 JATS 段落 ID、章节号、还是行号？
   **用输入现成的定位体系**，不要自造「Page 1」——如果原文没有页码，
   就不能把自建序号称作页码（这是评测明确的失分点）。
5. **`case_id`** 原样回填。

`task.md` 是任务说明，**不是论文正文**，不要从它里面抽断言。

### 第 1 步 · 划定可断言源区

只从**承载科研结论**的区段抽断言：摘要、结果、讨论、结论。
方法段的操作描述、引言的历史铺陈、致谢、参考文献**不抽断言**
（除非任务明确要求抽方法性断言）。

标记源区：`abstract` / `results` / `discussion` / `conclusion`；
每条断言记 `source_section`。**抽不出时不要跨区拼凑**。

### 第 2 步 · 断言拆解（决定「拆得细」）

按 `references/assertion-decomposition.md` 执行。核心规则：

- **一个断言 = 一个可判真假的命题**。含 `and` / `but` / `however` /
  `although` / 分号并列 / 多个独立结果的句子**必须拆**。
- **保留条件与限定**：`in vitro` / `at 25 °C` / `for n = 12` / `in mice` /
  `under visible light` / `compared with X` 必须进 `conditions` 字段，
  **不得**为了句子通顺而丢掉。
- **保留量级与强度**：`increased` / `decreased` / `no change` /
  `was associated with` / `correlated` / `caused` 的区别不能抹平；
  `significantly` 要带统计判据（若原文给了 p 值与效应量，进 `qualifiers`）。
- **主体不能漂**：把代词还原成论文里的实际主体（`it` → 具体材料/模型/队列）。
  主体还原不出 → 该句不抽，进 `uncertainties`。
- **否定要显式**：`did not` / `failed to` / `no significant` 必须在
  `polarity: negative` 体现，不能抽成肯定断言。

每条断言给：`assertion_id`（A1, A2…）、`text`（**单句、自足、不含代词**）、
`subject` / `predicate` / `object`（或 `qualifier`）、`conditions`、
`polarity`、`evidence_class`（`direct` / `inferred`）、`source_section`。

**颗粒度校准**：一条断言读出来，第三方不看原文也应能判真假。
如果必须回去看原文才知道在说什么 → 拆得不够或主体没还原。
如果一条断言里有两个动词各自带宾语 → 拆过头或拆不够，看是否可独立判断。

### 第 3 步 · 证据绑定（决定「对得上」）

对每条断言找**最小充分证据片段**（规则与判据见
`references/evidence-binding.md`）：

- **最小**：能支撑该断言的最短连续原文片段。整段搬运不合格；
  但过度截断导致丢失条件也不合格（**条件必须随证据一起出现**）。
- **充分**：片段本身（不看上下文）就足以支持断言。
  若必须加上上下文才成立 → 要么扩片段，要么降 `evidence_class` 为 `inferred`。
- **可定位**：给 `source_location`（用输入现成体系：`§results ¶3` /
  `JATS p-014` / `Discussion, para 2, sentences 3-4`）+ `char_span`（若有偏移）。
- **一对多**：一条断言可绑多条证据（如结果句 + 统计表）→ `supports_assertion_ids`
  反向在 evidence 里写，断言侧写 `evidence_ids`。
- **多对一**：同一片段支撑多条断言 → 允许，但每条断言的 `text` 必须各自独立成立。

`evidence_class` 判定：

| 类别 | 判据 | 例 |
|---|---|---|
| `direct` | 原文**明确陈述**该断言（同方向、同强度、同条件） | 原文 "X reduced Y by 18.4% (p<0.01)" |
| `inferred` | 原文数据/结论需**一步推理**才能得到该断言 | 原文给了两组合成率，断言「A 优于 B」 |

**禁止**：把 `inferred` 标成 `direct`；把共现写成因果；把综述转述当原始证据
（若原文说 "Smith et al. showed X"，则该证据支撑的是「Smith 等报告了 X」，
不是「X 成立」）。

### 第 4 步 · 来源元数据与版本链（决定「追得回」）

`source` 对象必须能支撑回溯：

- `paper_id`（DOI；无 DOI 用输入给的内部 id）
- `title` / `authors`（**原文顺序、原文拼写**）/ `year` / `venue`
- `version`（preprint v1 / published / JATS 版本号；不明写 `unknown`）
- `source_url` / `license`（输入给了才填）
- `retrieved_from`（`/input/case.json` 或具体文件）

**不得**把主论文的 DOI/作者套到另一篇材料上（多材料案例常见陷阱：
根 DOI 属于第一篇）。每篇材料独立一条 `source`。

### 第 5 步 · 质量检查（决定可信度）

逐条跑 `references/quality-checks.md` 的 7 项检查，每项给 `pass` / `fail` /
`not_applicable` + **判据**（`basis` 要写具体，不许写「已检查」）：

| 检查 | 抓什么 |
|---|---|
| `atomicity` | 断言是否含并列/转折/多命题 |
| `scope_preserved` | 条件、人群、剂量、体系是否丢失或扩大 |
| `evidence_sufficient` | 证据片段是否真的支撑（最小且充分） |
| `evidence_minimal` | 是否整段搬运/超长引用 |
| `relation_correct` | 因果 vs 相关 vs 共现是否被升级 |
| `subject_correct` | 主体是否被还原/错置（尤其代词与综述转述） |
| `provenance_complete` | 断言→证据→论文→作者→年→版本链是否完整 |

发现 `fail` 的处置：**能修就修（改断言文本或换证据），修不了就标 fail 并写明**。
**不许**把 fail 悄悄改成 pass——质量报告的价值就在诚实。

### 第 6 步 · 结构组装与序列化

按契约输出三段式（对齐 nanopublication 的 assertion / provenance /
publication-info 结构）：

- `assertions[]`：断言本体
- `evidence[]`：证据片段（`supports_assertion_ids` 反向引用）
- `source`：论文与版本元数据
- `quality_report`：整体检查 + 逐条检查
- `uncertainties[]`

**序列化纪律**（「读得懂」的硬要求）：

- 纯 JSON，UTF-8，无注释、无尾随逗号、无 `NaN`。
- ID 命名稳定：`A1..An`、`E1..En`（按断言/证据出现顺序，不复用、不跳号）。
- 交叉引用双向一致：`assertion.evidence_ids` ↔ `evidence.supports_assertion_ids`。
- 缺失值用 `null`（不是 `""`、不是 `"N/A"`、不是 `-1`）。
- 时间用 `YYYY` 或 `YYYY-MM-DD`；不给无法确定的精度。
- 字段名固定英文；**值**可以是中文（保留原文语言）。

### 第 7 步 · 产出与自检

写 `/app/output/result.json`。顺序：`status` / `status_reason` → `source` →
`assertions` → `evidence` → `quality_report` → `uncertainties`。

有余量时跑**一次** `python3 src/selfcheck.py /app/output/result.json`，
只修结构问题，**不要为过自检而改断言内容**。

## 输出契约

```json
{
  "case_id": "<原样回填；无则 unknown>",
  "status": "success|partial|unable",
  "status_reason": "<partial/unable 必填：拆到哪、卡在哪>",
  "document_type": "nanopublication|assertion-set",
  "source": {
    "paper_id": "<DOI 或内部 id>",
    "title": "", "authors": ["<原文顺序>"], "year": null,
    "venue": null, "version": "unknown",
    "source_url": null, "license": null, "retrieved_from": "/input/case.json"
  },
  "assertions": [{
    "assertion_id": "A1",
    "text": "<单句、自足、无代词的断言>",
    "subject": "", "predicate": "", "object": "",
    "qualifier": "<可选：数值/方向/统计量>",
    "conditions": ["<体系/剂量/温度/人群/对照>"],
    "polarity": "positive|negative",
    "evidence_class": "direct|inferred",
    "evidence_ids": ["E1"],
    "source_section": "abstract|results|discussion|conclusion"
  }],
  "evidence": [{
    "evidence_id": "E1",
    "snippet": "<最小充分原文片段，含条件>",
    "source_location": "<§results ¶3 / JATS p-014 / line 88>",
    "char_span": [0, 0],
    "supports_assertion_ids": ["A1"],
    "language": "en|zh",
    "note": ""
  }],
  "quality_report": {
    "assertion_count": 0,
    "evidence_count": 0,
    "checks": [{
      "check": "atomicity|scope_preserved|evidence_sufficient|evidence_minimal|relation_correct|subject_correct|provenance_complete",
      "result": "pass|fail|not_applicable",
      "basis": "<具体判据，一句话>",
      "assertion_ids": ["A1"]
    }],
    "summary": "<整体结论：多少 pass/fail，主要问题是什么>"
  },
  "uncertainties": []
}
```

## 硬性要求

- **每条断言单句、自足、可独立判真假**；`text` 里不得含 `and` 并列出的两个命题、
  不得用代词指代论文里的对象（`it` / `they` / `this` 都要还原）。
- **每条断言至少一条证据**（`evidence_ids` 非空）；找不到 → 断言不抽，
  把「本想抽但无证据」写进 `uncertainties`。
- **`snippet` 必须是原文片段**，不是改写、不是拼接、不是翻译；
  `source_location` 必须能在输入里定位到。
- **条件不得丢失**：`in vitro`、剂量、温度、人群、对照组——
  丢了就是把结论适用范围扩大，直接判 `scope_preserved: fail`。
- **`evidence_class` 诚实**：需推理才成立的一律 `inferred`。
- **溯源链完整**：每条断言都能沿 `evidence → source → paper_id/authors/year/version`
  回到原文；`null` 只在输入确实没给时使用。
- **双向引用一致**：`assertion.evidence_ids` 与 `evidence.supports_assertion_ids`
  互为镜像，无孤悬 ID、无重复 ID。
- **`quality_report.checks` 覆盖全部 7 项**；`fail` 必须写具体 `basis`，
  **不许把 fail 写成 pass**。
- 契约字段全部出现；可增字段，不可少。

## 降级与异常

按此顺序牺牲，每一步写进 `status_reason`：

1. 先保证 `assertions` + `evidence` 完整（这是评分核心）。
2. `basis` / `note` 缩成一句话，**不删条目**。
3. 论文超长：只覆盖前 N 个结论区段（优先 abstract + results），
   `status=partial` 并注明已覆盖区段与剩余区段。
4. 完全读不出原文才 `status=unable`。

| 情况 | 处置 |
|---|---|
| 扫描版无文本层 / 无法读到正文 | `status=unable`，说明缺文本层；不要凭题名推测结论 |
| 同一材料有多个版本（预印本+正式版） | `version` 分别记，断言取正式版，`uncertainties` 说明差异 |
| 多篇材料但根元数据属第一篇 | 每篇独立 `source`，**不套用**第一篇 DOI/作者 |
| 原文只有页序号无 PDF 页码 | 用输入现成定位（JATS ID/章节号），**不自造页码** |
| 行内公式/上下标被线性化 | 照抄线性化文本，在 `note` 标「原文为公式，已线性化」 |
| 证据跨图表 | `snippet` 写图表标题+关键行，`source_location` 指图表号，`note` 说明 |
| 断言与证据冲突（原文自相矛盾） | 不抽成 `direct`；标 `inferred` 或在 `uncertainties` 记冲突 |
| 结论依赖补充材料/未提供的底层数据 | **不推断数值**；断言降为 `inferred` 或标缺证据进 `uncertainties` |
| 断言主体还原不出 | 不抽，进 `uncertainties` |
| 判不出 direct 还是 inferred | 取 `inferred`（保守），`note` 说明 |
| 输出字段在输入中缺失 | 填 `null`，**不编造**，进 `uncertainties` |

## 自查清单（交付前逐项确认）

- [ ] `result.json` 存在；`case_id` 已回填；`output_contract` 字段齐全
- [ ] 每条 `text` 单句、自足、无代词、无并列双命题
- [ ] 每条断言 `evidence_ids` 非空，且每个 ID 在 `evidence` 中存在
- [ ] 每条 `snippet` 是原文片段，含条件限定，`source_location` 可定位
- [ ] `conditions` 里保留了体系/剂量/人群/对照等限定
- [ ] `polarity` 正确：否定结论未被抽成肯定
- [ ] `evidence_class` 诚实：需推理的标了 `inferred`
- [ ] `source` 元数据只含输入真实值，缺失为 `null`，未编造 DID/作者/年
- [ ] `quality_report.checks` 覆盖 7 项，`fail` 有具体 `basis`
- [ ] 双向引用一致（`evidence_ids` ↔ `supports_assertion_ids`），无孤悬 ID
- [ ] JSON 可被 `json.load` 直接解析；无注释/尾逗号/NaN
- [ ] 所有判断不出/冲突处已进 `uncertainties`
- [ ] 有余量时跑过 `python3 src/selfcheck.py /app/output/result.json`

## 判定优先级

1. **不编造**（断言、证据、元数据都必须在输入里找得到）——与之冲突的「更完整」一律放弃
2. **证据充分**（每条断言真被支撑）> 断言数量
3. **原子性**（可独立判真假）> 句子漂亮
4. **条件守恒**（不扩大结论适用范围）> 表达简练
5. **可解析**（结构合规、双向一致）> 字段丰富

**断言少但每条都站得住、都追得回，优于断言多却有一条编的。**

## 资源

- `SKILL.md`（本文件）：流程、契约、硬性要求、降级、自查
- `references/assertion-decomposition.md`：可断言判据、拆解算子、主体还原、颗粒度校准
- `references/evidence-binding.md`：最小充分判据、direct/inferred 判别、定位写法
- `references/quality-checks.md`：7 项检查的判据、常见 fail 模式、修法与记录写法
- `references/serialization.md`：字段字典、受控词表、ID 规则、JSON 序列化纪律
- `examples/assertion-examples.md`：10 组示意对照（拆解/证据/类别/溯源/反例）
- `examples/minimal-run/`：合成输入 + 示意输出（`case.json` / `result.json`）
- `src/selfcheck.py`：纯标准库结构自检（**只验结构，不生成内容**）
- `results/skill_manifest.json`：资源清单

依赖：Python 3.9+（仅标准库，自检可选）。断言拆解与证据绑定
**由你按上述规则逐条完成**，不依赖任何外部脚本或网络。
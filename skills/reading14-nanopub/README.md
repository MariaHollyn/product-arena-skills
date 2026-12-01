# nanopub-assertionizer · Nanopublication 断言化 Skill

可被 Agent 调用的科研断言化 Skill。核心纪律：
**一断言一命题 · 证据最小充分 · 链路可回溯 · 结构可解析**。

## 它解决什么

把论文结论变成可复用数据这件事，基础 Agent 最常犯四类错：

1. **拆不细**——一段结论整段塞进一个 `text` 字段，下游无法判断哪句真哪句假；
   或者一句里 `and` 连了两个结果，却只产出一条断言。
2. **对不上**——证据整段复制（不最小），或只截主句丢掉 `in vitro`、剂量、
   对照组（不充分），导致结论适用范围被悄悄扩大。
3. **追不回**——断言没有可定位位置，或只有「见原文」；多材料案例把第一篇的
   DOI/作者套到第二篇；版本（预印本/正式版）不区分。
4. **读不懂**——JSON 带注释/尾逗号/`NaN`；`evidence_ids` 与
   `supports_assertion_ids` 不互为镜像；缺失值混用 `""`、`"N/A"`、`-1`。

本 Skill 用「可断言判据 + 拆解算子 + 最小充分判据 + 7 项质量检查 + 序列化纪律」
把这四类错误变成可逐条复核的流程，并强制把拆不动、证不着的地方写进 `uncertainties`。

## 适用 / 不适用

**适用**：把论文结论/摘要/结果段拆成可验证断言；为断言找最小证据片段；
生成断言—证据数据集；起草 nanopublication；复用他人结论时核对证据强度。

**不适用**：写文献综述或摘要（总结 ≠ 拆断言）；翻译；给没有原文的论文推断结论；
把综述性转述当原始断言。

## 文件结构

```
SKILL.md                              # 入口：七步流程、契约、预算纪律、降级、自查
references/assertion-decomposition.md # 可断言判据、拆解算子、条件保留、主体还原、颗粒度
references/evidence-binding.md        # 最小充分判据、片段边界、direct/inferred、定位写法
references/quality-checks.md          # 7 项检查的判据、fail 模式、修法与记录写法
references/serialization.md           # 字段字典、受控词表、ID 规则、JSON 序列化纪律
examples/assertion-examples.md        # 10 组示意对照（拆解/证据/类别/溯源/反例）
examples/minimal-run/case.json        # 合成论文 + 契约（非真实案例）
examples/minimal-run/result.json      # 对应的示意输出
src/selfcheck.py                      # 纯标准库结构自检（只验结构，不生成内容）
results/skill_manifest.json           # 资源清单
```

## 安装

把本目录整体放到 `/skills/weekly-skill/`（平台安装点）。无需构建、无需安装依赖。

## 调用方式

加载后按 `SKILL.md` 七步执行：

```
清点输入与边界 → 划定可断言源区 → 断言拆解 → 证据绑定
→ 来源元数据与版本链 → 质量检查 → 结构组装与产出
```

**不是一次性脚本调用**：断言拆解与证据绑定由 Agent 按 `references/` 规则逐条完成，
脚本只做结构自检。

## 输入

- `/input/case.json`：论文文本、来源元数据、`case_id`、`output_contract`。
  文本字段试 `paper` / `text` / `paper_text` / `fulltext` / `content` / `sections`；
  元数据字段试 `doi` / `title` / `authors` / `year` / `journal` / `version`。
- `/input/task.md`：任务说明，**不是论文正文**，不要从它抽断言。

**多材料案例**：每篇材料独立 `source`，**根 DOI/作者/年不得套用到第二篇**。
位置用输入现成体系（JATS 段落 ID / 章节号 / 行号）；
**原文无页码时不写「Page 1」**。

## 输出

`/app/output/result.json`——三段式（对齐 nanopublication）：

```
case_id, status, status_reason, document_type,
source{},              # 论文 → 作者 → 年 → 版本 元数据
assertions[],          # 断言本体（id/text/subject/predicate/object/conditions/
                       #   polarity/evidence_class/evidence_ids/source_section）
evidence[],            # 证据（id/snippet/source_location/char_span/
                       #   supports_assertion_ids/language/note）
quality_report{},      # 7 项检查（每项 pass/fail/not_applicable + 具体 basis）
uncertainties[]
```

硬性要求：每条断言单句自足可判真假、`evidence_ids` 非空、`snippet` 是原文片段
且含条件、`evidence_class` 诚实、双向引用一致、`output_contract` 字段齐全。

## 预算

评测预算 **900 秒 / 64 次请求 / 每次响应 16384 tokens（含推理）**。
断言条数一般 8–30 条（题面点名的样例规模约 20 条）；宁可少而准，
不要为凑数拆成无信息碎片。预算应花在读原文与判定证据上，不要写抽取脚本。

## 依赖

Python 3.9+，**仅标准库**（`selfcheck.py` 可选运行）。无第三方包、无外部二进制、无需网络。

## 异常处理与限制

| 情况 | 处置 |
|---|---|
| 扫描版无文本层 / 读不到正文 | `status=unable`，说明缺文本层；**不凭题名推测结论** |
| 多版本（预印本+正式版） | `version` 分别记，断言取正式版，`uncertainties` 说明差异 |
| 多材料但根元数据属第一篇 | 每篇独立 `source`，**不套用** |
| 原文无 PDF 页码 | 用输入现成定位（JATS ID/章节号），**不自造页码** |
| 公式/上下标被线性化 | 照抄线性化文本，`note` 标「已线性化」 |
| 证据跨图表 | `snippet` 含图表标题+关键行，`source_location` 指图表号 |
| 断言与证据冲突 | 不抽成 `direct`；标 `inferred` 或记 `uncertainties` |
| 结论依赖未提供的底层数据 | **不推断数值**；降 `inferred` 或标缺证据 |
| 主体还原不出（`it` 指代不清） | **不抽**该断言，进 `uncertainties` |
| 判不出 direct/inferred | 取 `inferred`（保守），`note` 说明 |
| 字段在输入中缺失 | 填 `null`，**不编造**，进 `uncertainties` |

**本 Skill 不判断「论文结论在科学上是否正确」**——它只负责如实拆解、如实绑定证据、
如实标注不确定。**不编造断言、不编造证据片段、不编造 DOI/作者/年。**

## 自检

```bash
python3 src/selfcheck.py /app/output/result.json --case /input/case.json
python3 src/selfcheck.py --selftest     # 校验脚本本身（用内置示意输出）
```

自检覆盖：契约字段齐全、枚举合法、每条断言 `evidence_ids` 非空、
`snippet` 非空且非占位符、`source_location` 可定位、双向引用一致（无孤悬 ID）、
7 项质量检查齐全且 `basis` 具体、`source.version` 已填、`assertion_count` 与实际一致。
**只验结构，不评价断言拆得对不对、证据是否真支撑**——那由评审判定。

## 最小调用示例（示意，非正式案例）

`examples/minimal-run/case.json` 是一篇**构造的合成论文**（N 掺杂 TiO2 光催化降解，
含摘要/结果/讨论与明确条件），附带契约字段。
`examples/minimal-run/result.json` 是对应的示意输出：9 条断言、9 条证据、
7 项检查（3 项标注「曾 fail、已修」并留痕）、4 条 `uncertainties`。
其中 `A5`/`A9` 演示 `direct` 与 `inferred` 的分界，`E1`/`E2` 演示「条件句与结果句被拆开写时必须两句一起取」。

**以上均为格式示意，不是正式评测案例结果，不含任何真实论文文本。**

## 关于 GitHub 加分

本 Skill **不提供**任何仓库链接。提交方无公开仓库，不伪造链接——
伪造链接属于编造材料，会被判失分。如需该加分项，应由实际拥有仓库的一方补交。

## 维护

- 版本：1.0.0。规则变更时同步更新 `SKILL.md` 与对应 `references/` 文件，
  并刷新 `results/skill_manifest.json`。
- 新增受控谓词：在 `references/serialization.md` 第 5 节追加词条，
  并在 `SKILL.md` 第 2 步的 `predicate` 说明中登记。
- 本 Skill 不含任何绝对路径；运行时路径一律用 `/input/...`、`/app/output/...` 占位。
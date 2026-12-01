# 字段字典、受控词表与序列化纪律

本文件解决「读得懂」：导出结构符合约定字段与序列化形态，
下游程序**可直接解析、不需人工清洗**。

## 1 顶层结构（三段式，对齐 nanopublication）

| 段 | 本契约字段 | 对应 nanopublication |
|---|---|---|
| 断言 | `assertions[]` + `evidence[]` | assertion graph |
| 溯源 | `source` + `quality_report` | provenance graph |
| 出版信息 | `case_id` / `version` / `license` / `document_type` | publication info |

三段缺一即结构不完整。若 `output_contract` 用不同字段名，**以契约为准**，
但语义三段必须齐。

## 2 `assertions[]` 字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `assertion_id` | string | 是 | `A1`…`An`，按出现顺序，不复用不跳号 |
| `text` | string | 是 | 单句、自足、无代词、无并列双命题 |
| `subject` | string | 是 | 原文实际主体（已还原代词） |
| `predicate` | string | 是 | 受控词表（见第 5 节） |
| `object` | string | 是 | 宾语/受事；比较型为被比较对象 |
| `qualifier` | string/null | 否 | 数值、方向、统计量、效应量 |
| `conditions` | string[] | 是 | 体系/剂量/温度/人群/对照；无则 `[]` |
| `polarity` | string | 是 | `positive` / `negative` |
| `evidence_class` | string | 是 | `direct` / `inferred` |
| `evidence_ids` | string[] | 是 | 非空，指向 `evidence[].evidence_id` |
| `source_section` | string | 是 | `abstract` / `results` / `discussion` / `conclusion` |

## 3 `evidence[]` 字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `evidence_id` | string | 是 | `E1`…`En` |
| `snippet` | string | 是 | **原文片段**（不改写/不拼接/不翻译），含条件 |
| `source_location` | string | 是 | 用输入现成定位体系（见第 7 节） |
| `char_span` | [int,int]/null | 否 | 全文偏移；无全文则 null |
| `supports_assertion_ids` | string[] | 是 | 非空，与断言侧互为镜像 |
| `language` | string | 是 | `en` / `zh` / `other` |
| `note` | string | 否 | 公式线性化、跨图表等说明 |

## 4 `source` 字段

| 字段 | 类型 | 缺失时 |
|---|---|---|
| `paper_id` | string | 用输入内部 id；仍无则 null + `uncertainties` |
| `title` | string | null |
| `authors` | string[] | `[]`（不是 null，保持类型一致） |
| `year` | int/null | null，**不猜** |
| `venue` | string/null | null |
| `version` | string | `unknown`（不是 null） |
| `source_url` | string/null | null |
| `license` | string/null | null |
| `retrieved_from` | string | `/input/case.json` 或实际文件路径 |

**多材料案例**：每篇材料独立一条 source（可放在 `source.papers[]`），
**根 DOI/作者/年不得套用到第二篇**。

## 5 受控词表

### `predicate`

| 词 | 含义 | 对应原文典型表述 |
|---|---|---|
| `increases` | 提高/增大 | increase, enhance, raise, improve (+metric) |
| `decreases` | 降低/减小 | decrease, reduce, lower, inhibit |
| `causes` | 因果 | cause, result in, lead to, induce |
| `associated_with` | 相关 | be associated with, correlate with（弱） |
| `correlated_with` | 统计相关 | correlated with（明确统计相关） |
| `outperforms` | 优于（比较） | outperform, better than, superior to |
| `no_difference` | 无差异 | no significant difference, comparable |
| `supports` | 支持（结论/假设） | support, be consistent with |
| `contradicts` | 反对/相悖 | contradict, inconsistent with, challenge |
| `uses` | 使用（方法/材料） | use, employ, adopt |
| `produces` | 产生/生成 | produce, yield, generate |
| `requires` | 依赖/需要 | require, depend on |
| `precedes` | 时序先于 | before, prior to（时序≠因果） |
| `reports` | 报告（转述） | report, show (in citation context) |
| `other:<原文动词>` | 词表外 | 保留原文动词，不硬套 |

### `polarity`

`positive`（断言成立）/ `negative`（断言不成立或效应缺失）。

### `evidence_class`

`direct` / `inferred`（判据见 `references/evidence-binding.md` 第 4 节）。

### `source_section`

`abstract` / `results` / `discussion` / `conclusion` / `other:<名称>`。

## 6 ID 与交叉引用规则

1. `A1..An`、`E1..En` 按**首次出现顺序**编号，连续不跳号。
2. ID 一旦分配**不复用**（删除某条后不把它的 ID 给新条目，宁可有空号——
   但更推荐交付前重排成连续）。
3. 双向镜像：
   - `assertion.evidence_ids` 里每个 ID 都在 `evidence[]` 存在；
   - `evidence.supports_assertion_ids` 里每个 ID 都在 `assertions[]` 存在；
   - 若 A1 的 `evidence_ids` 含 E3，则 E3 的 `supports_assertion_ids` 必含 A1。
4. 无孤悬 ID：不被任何断言引用的 evidence 应删除或说明。
5. `quality_report.checks[].assertion_ids` 可为空数组（当检查是全局性时）。

## 7 位置写法规范

| 输入给的定位体系 | `source_location` 写法 |
|---|---|
| JATS 段落 ID | `"JATS p-014"` |
| 章节+段落+句 | `"§Results ¶3, sentences 2-3"` |
| 行号 | `"lines 88-89"` |
| 字符偏移 | `char_span: [1204,1268]`（`source_location` 仍写可读定位） |
| 表格 | `"Table 2, row 'X vs Y'"` |
| 图 | `"Fig. 3, caption + panel B"` |

**禁止**：原文无页码时写 `Page 1` / `第 3 页`；写「见原文」「Results 部分」。

## 8 JSON 序列化纪律

- UTF-8，无 BOM。
- **标准 JSON**：无注释、无尾随逗号、无单引号、无 `NaN` / `Infinity`。
- 缺失值 `null`；数组无内容 `[]`；**不用** `""` / `"N/A"` / `-1` / `"未知"` 混淆类型。
- 数字类型：`year` 是整数；`char_span` 是两个整数。
- 字符串内换行用 `\n`，不写字面换行破坏 JSON。
- 中文字符**不转义**（`ensure_ascii=False`），保持可读。
- 字段顺序按契约顺序（人类可读性优先，JSON 本身无序）。
- 单个 `snippet` 建议 ≤ 600 字符；超长说明片段不最小。

## 9 下游可解析自检（人工执行）

```
1. python3 -c "import json;json.load(open('result.json'))"  → 必须成功
2. 每条断言 evidence_ids 非空
3. 双向引用一致（脚本 src/selfcheck.py 会查）
4. 无 null 出现在必填字段
5. 无 "N/A" / "TODO" / "..." 等占位串
```

## 10 判断不了怎么办

- 字段语义与契约冲突 → **以契约字段名为准**，语义映射写进 README/manifest。
- 某字段值不确定 → `null` + `uncertainties`，**不编造**。
- 受控词表找不到合适 predicate → `other:<原文动词>`，
  并在 `uncertainties` 提议新增词条（便于本 Skill 后续维护）。
- 定位体系混杂（部分段有 ID、部分没有）→ 优先统一到最细粒度可用体系，
  无法统一处注明（如 `"§Discussion ¶2 (no JATS id)"`）。
# 证据绑定判据（最小充分 + 可定位）

本文件解决「对得上」：每条断言找到**真正支撑它**的**最小**证据片段，
位置可指出，且区分直接证据与间接推论。

## 1 「最小充分」两难的正确解法

| 做法 | 判定 | 原因 |
|---|---|---|
| 整段复制进 `snippet` | ❌ 不最小 | 下游无法判断哪句是证据，也无法复用 |
| 只截主句、丢掉 `in vitro` | ❌ 不充分 | 条件丢失 → 结论适用范围被扩大 |
| 主句 + 承载条件的同一句/紧邻分句 | ✅ 最小充分 | 片段自足且不冗余 |
| 主句 + 三句上下文才成立 | ⚠️ 降级 | 应改判 `inferred`，或承认证据跨句 |
| 改写/拼接/翻译原文 | ❌ 违规 | `snippet` 必须是原文片段 |

**判据一句话**：把 `snippet` 单独拿出来给第三方看，他能说「这条断言成立」，
且删掉其中任何一句/分句后就不再成立 → 这就是最小充分。

## 2 片段边界规则

- **起点**：从该断言的**主语**或承载条件的从句开始。
  不要从「However,」这类连接词开始（连接词属上下文，不是证据）。
- **终点**：到该断言**结论落点**为止。不带入下一句无关内容。
- **可跨句**（最多 2–3 句）仅当：条件句与结论句被拆开写（`In mice, X was
  administered daily. Tumor volume decreased by 42%.`）→ 两句都要，因为
  单取第二句丢条件。
- **可跨段**：一般不允许。跨段说明证据分散，应降 `evidence_class` 为
  `inferred` 或拆断言。
- **表格/图表**：`snippet` 写「表标题 + 相关行原文」；
  `source_location` 给 `Table 2, row "X vs Y"`。

## 3 `source_location` 写法

**用输入现成的定位体系**，按优先级：

1. **JATS 段落 ID**（输入给 `p-014` 之类）→ `"JATS p-014"`。
2. **章节 + 段落 + 句** → `"§Results ¶3, sentences 2-3"`。
3. **行号**（输入是纯文本带行号）→ `"lines 88-89"`。
4. **字符偏移**（有全文时）→ `char_span: [1204, 1268]`，可辅以上述任一种。

**禁止**：
- 原文无页码时自造「Page 1」「第 3 页」。
- 只写「见原文」「Results 部分」这种不可定位的笼统出处。
- 把自建序号（第 1 段/第 2 段）称作原 PDF 页码。

## 4 `direct` vs `inferred`

| 类别 | 判据（三同） | 例 |
|---|---|---|
| `direct` | 原文**明确陈述**该断言：同方向、同强度、同条件范围 | 原文 `X reduced Y by 18.4% (p<0.01) in mice` → 断言 `X reduced Y by 18.4% in mice` |
| `inferred` | 原文数据/表述需**至少一步推理**（比较、综合、外推、机制归因） | 原文给 X、Y 两组降解率 92% / 48% → 断言 `X outperformed Y`（原文未直说"优于"） |

**边界情形**：

- 原文说 `X was associated with Y` → 断言 `X is associated with Y` 是 `direct`；
  断言 `X causes Y` 是 `inferred`（且其实是升级，应判 `relation_correct: fail`）。
- 原文说 `Smith et al. (2020) showed X` → 关于「X 成立」的断言是 `inferred`；
  关于「Smith 等报告了 X」的断言是 `direct`。**两者不可混。**
- 原文说 `these results suggest Z` → 断言 `Z` 是 `inferred`，
  断言 `the authors suggest Z` 是 `direct`。

## 5 综述转述陷阱（最常被抓）

论文引述他人工作时，证据支撑的是**转述行为**，不是**被转述结论**。

| 原文 | 错误做法 | 正确做法 |
|---|---|---|
| `Previous studies have shown that N-doping narrows the band gap [5].` | 抽断言「N 掺杂使带隙变窄」标 `direct` | 抽断言「既有研究报道 N 掺杂使带隙变窄」`direct`（`subject: previous studies`）；若要抽「N 掺杂使带隙变窄」则为 `inferred` 且证据应指向文献 [5] 原文（本案例通常没有） |

**规则**：证据必须来自**本文文本**；本文转述他人结论时，
只能断言「转述内容」，不能断言「被转述结论为真」。

## 6 共现 vs 因果

| 原文 | 可抽 | 不可抽 |
|---|---|---|
| `X and Y were both elevated in the treatment group` | `X was elevated` + `Y was elevated`（2 条 direct） | `X causes Y` |
| `X treatment resulted in Y increase` | `X treatment resulted in Y increase`（direct） | — |
| `Y increase was observed after X treatment` | 「X 处理后观察到 Y 上升」（direct） | `X causes Y`（时序 ≠ 因果） |

## 7 一对多 / 多对一

- **一断言多证据**：结果句 + 统计表 + 图 → `evidence_ids: ["E3","E7"]`；
  每条证据 `supports_assertion_ids` 都含该断言。
- **一证据多断言**：同一句支撑两条断言 → 允许，
  但**每条断言必须能独立判真假**（否则是拆解不合格）。
- **孤悬证据**（不支撑任何断言）→ 删掉，或说明为何保留。

## 8 找不到证据怎么办

1. 先在全文找同义表述（作者可能换个说法重复结论）。
2. 仍找不到 → **不抽该断言**，在 `uncertainties` 写
   「§X 提到 [大意]，但全文无明确证据句支撑，未抽断言」。
3. **绝不**：把主题相近的另一句当证据；用模型知识补证据；
   从摘要的模糊表述反推具体数值。

## 9 记录写法

```json
{"evidence_id":"E2",
 "snippet":"In mice fed a high-fat diet, compound 7 (10 mg/kg, daily) reduced
            tumor volume by 42% compared with vehicle (p < 0.01, n = 12).",
 "source_location":"§Results ¶3, sentences 2",
 "char_span":[2281,2409],
 "supports_assertion_ids":["A2"],
 "language":"en",
 "note":"片段含体系(mice)、剂量、对照与统计量，均为 A2 的必要限定。"}
```

反例（不合格）：

```json
{"evidence_id":"E2","snippet":"Results showed that compound 7 reduced tumor
  volume.","source_location":"Results","supports_assertion_ids":["A2"]}
```
问题：①改写而非原文；②丢剂量/对照/统计；③位置不可定位。
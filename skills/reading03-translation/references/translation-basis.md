# 译法依据（basis）、置信度与核验模板

`basis` 与 `confidence` 是"可核验"得分的直接来源：评审要能凭一句话判断
"这段的译法是否站得住"。字段空着或写"已翻译"= 该段不可核验。

## 一、basis 编码表

格式：`<编码>：<一句人话依据>`。编码取下表之一，可组合（用 `+` 连接，最多两项）。

| 编码 | 何时用 | 一句话依据怎么写 |
|---|---|---|
| `literal` | 普通陈述句，结构可直译 | "主谓宾顺序与原文一致，无重排" |
| `term-locked` | 段内命中术语表 | "photocatalytic degradation 按术语表译'光催化降解'" |
| `reordered` | 长定语/被动/插入语需重排 | "英文后置定语前置为中文定语，信息重心不变" |
| `sentence-split` | 英文长句拆为中文短句 | "原文 1 句含 3 个并列分句，拆为 3 句，分句主语各自补出" |
| `sentence-merge` | 中文短句合为英文合句 | "原文 2 句共用主语，合为 1 句，第二句主语省略" |
| `formula-kept` | 段内含公式/符号 | "公式 $E_g = h\nu$ 原样保留，仅译外围叙述" |
| `caption-kept-number` | 图表标题 | "标题文字译出，编号 Fig. 3 保留为图 3" |
| `joined-across` | 跨页/跨栏续接 | "p3c2¶4 末句与 p4c1¶1 首句为同一句，已合并" |
| `flagged` | 译法待确认 | "this 的先行词不唯一（§2.2 或 §2.3 的方法），按最近先行词处理" |

**禁止写法**：`"已翻译"`、`"直译"`（无说明）、`"按学术惯例"`（无具体依据）、
留空。依据必须能被第三人在原文里验证。

## 二、示例（合成材料，非真实案例）

| 原文 | 译文 | basis |
|---|---|---|
| `The samples were characterized by XRD (Fig. 2).` | `样品的物相经 XRD 表征（图 2）。` | `term-locked+reordered：XRD 按术语表保留原文，Fig. 2→图 2 编号不变；英文被动转中文主动，主语"样品"前置` |
| `Although the activity increased, the stability did not improve.` | `尽管活性有所提高，稳定性却未见改善。` | `literal：让步关系（Although）与否定（did not improve）均保留` |
| `It may be that surface defects dominate.` | `表面缺陷可能起主导作用。` | `reordered+flagged：It may be that 的弱情态保留为"可能"；"dominate"译为"起主导作用"属推断性措辞，已入 uncertain` |

## 三、confidence 三档

| 档 | 判据 | 交付影响 |
|---|---|---|
| `high` | 术语命中、关系全部核对通过、无疑点 | 正常交付 |
| `medium` | 术语无定译采用括注、或语序重排较大但关系已核 | `uncertainties` 必须有对应条目 |
| `low` | 指代不明、扫描件字迹不清、公式与文字交叠、语义有两种读法 | 必须入 `uncertainties`，且计入 `status_reason` |

**不许全 `high`**：若全文 `high` 而 `uncertainties` 为空，说明没做存疑识别。
真实论文翻译几乎必然存在 ≥1 处指代或术语歧义。

## 四、uncertainties 条目规范

```json
{"location": "p4c2¶2",
 "issue": "原文 this discrepancy 指向前两段中的哪个差异不唯一",
 "handling": "按最近先行词译为'这一差异'，未指名具体差异",
 "needs_human": true}
```

| 字段 | 要求 |
|---|---|
| `location` | 必填，`source_anchor` 同格式；不可写"全文" |
| `issue` | 写清**哪里不确定**、不确定的是什么（术语/指代/数值/结构/字迹） |
| `handling` | 写清**你怎么处理的**——保留模糊、括注原文、按最近先行词、跳过不译 |
| `needs_human` | `true` = 需人工定夺（术语定名、指代消解、缺页补译）；`false` = 已在译文中自洽处理但需知会 |

**反例**（不算诚实标注，算敷衍）：`"部分术语翻译不确定"`、`"原文有些地方不清楚"`。

## 五、核验记录模板（写成 status_reason 的一两句话）

```
status=success, status_reason=""
status=success, status_reason="全篇 42 段已译；九项保留检查全 pass；
  术语表 18 条已回扫，修正 3 处漂移；3 处指代不唯一已标注（p4c2¶2 等）。"
status=partial, status_reason="已译 §1–§4 共 31 段（p1–p7）；§5 讨论与参考文献
  未译（预算耗尽）；preserved_check 的 formulas/relation 两项未核；
  缺 p8（PDF 缺页），未知该页内容。"
status=unable, status_reason="PDF 无文本层，逐页转图后仍无法辨认正文（正文为
  低分辨率扫描），仅确认版式；未产出译文。"
```

## 六、自检顺序（按成本从低到高，时间不够就停在下一条）

1. `case_id` / `status` / `status_reason` 三件套存在且一致
2. `paragraphs` 非空，每条字段齐（缺 `basis` 的最容易被扣分）
3. 段数与 `coverage` 自洽
4. `preserved_check` 九键齐
5. 数值/引文/图表编号抽检 3 条
6. `uncertainties` 至少覆盖所有 `confidence=low` 的段
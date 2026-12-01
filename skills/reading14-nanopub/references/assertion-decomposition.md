# 断言拆解判据

本文件解决「拆得细」：把结论段变成**一条条可独立判真假的科研断言**，
保留条件与限定，不把整段塞进一个字段。

## 1 什么是一「条」断言

判定三个条件，全部满足才算一条合格断言：

| 条件 | 判据 | 反例 |
|---|---|---|
| **可独立判真假** | 单独拿出来，第三方能说「对 / 错 / 证据不足」 | 「结果见下文」不可判 |
| **单一命题** | 只有一个主谓宾（+ 限定），不含并列/转折/条件分句的第二个结论 | 「X 提高 Y 且 Z 降低 W」→ 拆两条 |
| **自足** | 不含代词、不含「上述」「该方法」等依赖上下文的指代 | 「它显著提高了效率」→ 主体未还原 |

## 2 必须拆的信号（拆解算子）

| 原文信号 | 拆法 | 例 |
|---|---|---|
| `and` 连接两个独立结果 | 拆成两条 | `A reduced X and B increased Y` → 2 条 |
| `but` / `however` / `whereas` / `in contrast` | 拆成两条，第二条记 `contrast` 关系 | `A worked in vitro, but failed in vivo` → 2 条 |
| `although` / `while`（让步） | 让步内容单独成条（常是限制条件） | `Although small, the effect was significant` → 效应存在 + 效应量小 |
| 分号并列 | 拆 | `...; moreover, ...` |
| 一句含「方法 + 结果 + 解释」 | 至少拆「结果」与「解释」；解释常为 `inferred` | `X increased Y, suggesting Z` → 断言 Y↑（direct）+ 断言 Z（inferred） |
| 多个指标同句 | 每指标一条（若各自有独立数值/方向） | `Ra and Rq both decreased` → 2 条 |
| 多个群体/条件同句 | 每条件一条，条件进 `conditions` | `in mice and in rats` → 2 条 |

**不要过度拆**：同一个主谓宾的不同修饰（`significantly`、`by 18.4%`）
属于同一条断言的 `qualifier`，不拆。拆到「一个数字一条」是碎片化，会被判
`atomicity` 过度。

## 3 条件与限定必须保留

下表任一项在原文出现，就必须进 `conditions`（或 `qualifier`），**不得省略**：

| 类型 | 例 | 丢失后果 |
|---|---|---|
| 实验体系 | `in vitro` / `in vivo` / `in silico` / `in mice` / 细胞系 | 结论适用范围被无限扩大 |
| 剂量/浓度 | `at 10 mg/L` / `0.5 wt%` | 变成无条件成立 |
| 温度/压力/气氛 | `at 25 °C` / `under N2` / `1 atm` | 可复现性丢失 |
| 时间窗 | `within 60 min` / `after 12 weeks` | 效果时限不明 |
| 样本量与统计 | `n = 12` / `p < 0.01` / `95% CI` | 显著性无法核 |
| 对照 | `compared with placebo` / `versus undoped` | 变成绝对陈述 |
| 人群/物种 | `in adults aged 18-65` / `C57BL/6 mice` | 外推性错误 |
| 光照/激发条件 | `under visible light (λ > 420 nm)` | 条件关键缺失 |
| 地理/制度范围 | `in China` / `EU-27` | 适用范围扩大 |

**位置规则**：条件放 `conditions`（数组，每项一句话）；
数值与统计量放 `qualifier`；两者都出现就都写。

## 4 主体还原

代词必须换成原文里的实际对象：

| 原文 | 还原后 |
|---|---|
| `It significantly reduced tumor volume.` | `Compound 7 significantly reduced tumor volume in mice.` |
| `This suggests that the pathway is conserved.` | `The observed expression pattern suggests that the pathway is conserved.` |
| `They reported a 43.7% response rate.`（综述转述） | `Smith et al. (2020) reported a 43.7% response rate.` |

**还原不出**（原文本身就没指明）→ **不抽该条**，写进 `uncertainties`
「§X ¶Y 主体不明（`it` 指代不清），未抽断言」。

## 5 强度与关系词不得升级

| 原文 | 可抽 | 不可抽 |
|---|---|---|
| `was associated with` | `X was associated with Y`（predicate: associated_with） | `X causes Y` |
| `correlated with` | `correlated_with` | `causes` |
| `may reduce` / `could improve` | 保留 `may` / `could` 进 `qualifier` | `reduces` |
| `did not reach significance` | `polarity: negative` + qualifier | 「showed a trend」 |
| `no significant difference` | `no significant difference`（negative） | 「similar」（强度不同） |
| `suggests` | `suggests`（predicate 保留弱断言） | `demonstrates` |

`predicate` 用受控词表（见 `references/serialization.md`），
没有合适词时用 `other:<原文动词>`，**不要**硬套到 `causes` / `increases`。

## 6 颗粒度校准（自问三题）

1. **不看原文能判真假吗？** 不能 → 主体没还原或条件没写全。
2. **一条里有两个能各自为真的命题吗？** 有 → 拆。
3. **拆出来的每条都有独立信息量吗？** 没有（只是同一命题的修饰）→ 合并。

目标：一段 5 句的结论，通常产出 **3–8 条**断言。一篇论文通常
**8–30 条**。一条断言对应原文常常是 1 句，但不强制 1:1。

## 7 三类特殊结构

### 7.1 「X 优于 Y」（比较型）

抽成**一条**比较断言，不拆成两条各自性能：`X outperformed Y on metric M`
（`subject: X`，`predicate: outperforms`，`object: Y`，`qualifier: M, Δ值`）。
若原文同时给了 X 和 Y 的绝对数值，可作为**第二条**「Y 的数值为 ...」断言，
但要能独立判真假。

### 7.2 「机制解释」（因果链）

`X increased Y, which suggests Z mediates the effect` →
- 断言 1：`X increased Y`（`direct`，证据是结果句）
- 断言 2：`Z mediates the effect of X on Y`（`inferred`，证据是讨论句，
  且 `note` 说明「原文为推测性表述 `suggests`」）

**不得**把断言 2 标 `direct`。

### 7.3 「阴性结果」

`X did not improve Y (p = 0.62)` → 一条断言，`polarity: negative`，
`qualifier: "p = 0.62"`，`evidence_class: direct`。
**不要**因为「没效果」就不抽——阴性断言同样有价值，且常被漏抽。

## 8 判断不了怎么办

- 句子语义模糊（缩写未展开、术语歧义）→ 先查同文其他段落是否定义；
  仍不明 → **不抽**，进 `uncertainties`。
- 一句话可拆成两种不同粒度 → 取「能独立判真假的最粗粒度」，`note` 说明。
- 原文结论与常识冲突 → **照原文抽**，在 `uncertainties` 记
  「原文结论与领域常识相悖，按原文抽取，未做纠正」。
  本 Skill **不改写论文结论**，只负责如实抽取与溯源。
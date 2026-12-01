# 论文卡片：固定字段、取值来源、局限来源判定

卡片是**跨论文可比较**的唯一手段：字段固定，值必须来自原文。字段一改，
历史笔记就不可比；值一编，整份笔记不可信。

## 一、字段总表

| 字段 | 类型 | 必填 | 取值来源（原文哪里） | 样本 |
|---|---|---|---|---|
| `title` | string | 是 | 首页标题**照抄**（不改大小写/副标题） | `Visible-Light Photocatalytic Degradation of MB over N-Doped TiO2` |
| `authors` | string[] | 是 | 作者行，按原文顺序 | `["A. Author", "B. Author"]` |
| `year` | int\|null | 是 | 首页/页脚/DOI；无则 `null` | `2024` |
| `venue` | string\|null | 是 | 期刊/会议名；无则 `null` | `J. Catal.` |
| `research_question` | string | 是 | 摘要末句 + 引言末段的目标陈述 | 见下 |
| `data` | object | 是 | 方法节 / 材料节 | `{"source":"...","n":"...","range":"...","type":"..."}` |
| `method` | object | 是 | 方法节，含子节 | `{"name":"...","conditions":[...]}` |
| `main_findings` | string[] | 是 | 结果节小结论 + 结论节（2–5 条） | 见下 |
| `contribution` | string | 是 | 结论节"we show/demonstrate..." | 见下 |
| `limitations` | object[] | 是 | 局限节 / 讨论节末 / 结论节 | `[]` + note 亦可 |
| `keywords` | string[] | 否 | 原文关键词行；无则 `[]` | `["photocatalysis"]` |

## 二、research_question 怎么写

**合格**（作者措辞，可指回原文）：
> "本文考察 N 掺杂 TiO2 在可见光下对亚甲基蓝的降解活性，并检验掺杂是否相较比表面积
> 主导该活性。"

**不合格**（替作者升华 / 泛化 / 引入未验证目标）：
> "探索新型高效光催化剂以解决水污染问题。" ← 领域套话，不是本文问题

**判定**：能否在原文找到对应句？找不到 → 你写的是自己的框架，删掉重写。

## 三、data 四键（缺一降 confidence）

| 键 | 填什么 | 常见不合格 |
|---|---|---|
| `source` | 数据/材料/被试来源（合成？商业购买？公开数据集？现场采样？） | "实验数据" |
| `n` | 样本量/重复次数/被试数（含单位） | "若干" |
| `range` | 时间范围、空间范围、浓度范围、站点数 | 空 |
| `type` | 数据类型（光谱、问卷、观测、模拟） | 空 |

无对应信息的键填 `null`（**不要留空字符串，也不要编**）。

## 四、method.conditions（**最容易失分**）

`conditions[]` 必须含**数值 + 单位 + 因子名**。方法与条件分离是本 Skill 的核心要求：
只有方法名而无条件的笔记，无法复现、无法比较。

| 学科 | 至少要写 |
|---|---|
| 化学/材料 | 温度、浓度、pH、时间、光照/气氛、试剂当量、仪器型号 |
| 生物/医学 | 物种/细胞系、n（生物重复 vs 技术重复）、剂量、给药途径、终点指标、统计检验 |
| 生态/环境 | 站点数、季节、深度、采样方法、仪器、精度 |
| 计算/材料模拟 | 泛函/基组或力场、截断能、k 点、超胞尺寸、软件与版本 |
| 社科/问卷 | 抽样方式、有效回收率、量表来源、控制变量、模型设定 |

**示例**：
```json
"method": {"name": "photocatalytic degradation test",
 "conditions": ["catalyst 50 mg", "MB 100 mL at 10 mg/L", "lambda > 420 nm",
                "25 °C", "dark stirring 30 min before irradiation", "n = 3"]}
```

**反例**：`"conditions": ["visible light", "room temperature"]` ← 无数值，不达标。

## 五、main_findings 三条写法要求

1. **含数值与方向**：`92% degradation at 60 min` 而不是"降解效果显著"。
2. **含条件**：`under visible light (lambda > 420 nm)`。
3. **不越界**：只写作者明确陈述的；机制推断放 `knowledge_items` 的 `interpretation`
   或 `uncertainties`，不塞进 `main_findings`。

## 六、limitations 来源判定（**硬性**）

| `provenance` | 判据 | 处置 |
|---|---|---|
| `author_stated` | 原文有明确句子："a limitation of this study is…"、"future work should…"、讨论节末的边界声明 | 直接引，`anchor` 指向该句 |
| `inferred` | 你从方法/样本/设计推出的局限（如"仅单一 pH"、"样本量小"） | **必须**同时进 `uncertainties` 且 `needs_human: true` |

原文**无**局限章节时：

```json
"limitations": [],
"notes": "原文未设局限章节，未作推断以避免超出原文范围"
```

**禁止**：把 `inferred` 说成作者自述；把"样本量小"这类通用批评当成本文局限而不标 `inferred`；
为了"卡片完整"硬凑三条局限。

## 七、contribution 的一句式

写作者**声称**的贡献，不是公认的重要性：

> 合格：`"作者声称首次在可见光下实现 N 掺杂 TiO2 对 MB 的稳定降解。"`
> 不合格：`"该工作推动了光催化水处理领域的发展。"` ← 领域评价，不是作者声称

原文有 `novel/first/we demonstrate` 时可保留其强度，但**标注这是作者声称**，
不外扩为事实。

## 八、卡片完整性等级

| 等级 | 判据 | 对交付的影响 |
|---|---|---|
| `full` | 全部必填字段有值，conditions 有数值 | 正常 |
| `partial` | 有 1–2 个必填字段为 `null`/`[]` 且已说明原因 | 可 `success`，但 `status_reason` 说明 |
| `degraded` | research_question 或 main_findings 缺失/为空 | 必须在 `status_reason` 声明，倾向 `partial` |

`research_question` 与 `main_findings` **不允许同时为空**——那就等于没读论文。
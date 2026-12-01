# 机器可验 / 人确认拆分

笔记的价值在于**能被别人复核**。可复核性分两档：机器能验的（字符串/数值比对）
与人才能判的（因果、外推、价值）。混在一起 = 笔记看起来丰富但无法审计。

## 一、三桶定义

| 桶 | 定义 | 判据 |
|---|---|---|
| `machine` | 第三方可在原文用**字符串/数值比对**直接验证真伪 | 数值、单位、条件、图号、引文、样本量、方法名 |
| `human` | 需人判断语义、因果、外推、取舍 | 机制解释、因果归属、跨文献优劣、重要性声称 |
| `unverified` | 当前材料不足以验证（摘要与正文不符、图表读不出、缺页） | 无法定位到支撑句 |

**每条 item 恰好归入一桶**，不重复、不遗漏。`verification_split` 三桶都要出现。

## 二、按断言类型分类（查表即得）

| `claim` 类型 | 典型措辞 | 归属 | 理由 |
|---|---|---|---|
| 数值结果 | "降解率达 92%" | `machine` | 可与原文数值逐字比对 |
| 条件/参数 | "在 25 °C、pH 7 下" | `machine` | 可核对 |
| 样本量 | "n = 3 次独立实验" | `machine` | 可核对 |
| 图表指向 | "Fig. 3b 显示带隙 2.85 eV" | `machine` | 可核对图号与数值 |
| 方法/仪器 | "用 XRD 表征" | `machine` | 可核对方法名 |
| 定义/术语 | "把 X 定义为 Y" | `machine` | 可逐字核对定义句 |
| 直接引用结论（有原文句） | "作者报告 A 显著高于 B（p < 0.05）" | `machine` | 可核对统计写法 |
| 相关关系 | "A 与 B 正相关" | `machine`（若原文明确写 correlate） | 可核对措辞 |
| **因果归属** | "掺杂**导致**活性提高" | `human` | 需判断是否有因果实验设计 |
| **机制解释** | "因为掺杂窄化了带隙，所以……" | `human` | 作者假设，非直接观测 |
| **外推/泛化** | "该方法可推广到其他染料" | `human` | 超出数据范围 |
| **强度/重要性声称** | "首次实现 / 显著优于文献" | `human`（且标 author_stated） | 价值判断 + 需跨文献 |
| **跨文献比较** | "优于 Smith 等 (2020) 的 78%" | `human` | 需核对另一篇论文条件是否可比 |
| **最优性** | "本文样品活性最高" | `human` | 限本文样本内，需判断比较范围 |
| **取舍/推荐** | "建议优先采用 A 路线" | `human` | 价值判断 |

**推论**：一条 item 的 `claim` 若同时含数值与因果（"掺杂导致活性提高 3 倍"），
**拆成两条**：数值部分 `machine`，因果部分 `human`。这是最常见也最必要的拆分。

## 三、`machine` 项的 `how` 怎么写

```json
{"ref": "K0007", "check": "numbers", "how": "对照 p7c1¶2 原文 'reached 92% within 60 min'"}
```

`check` 取值固定：`numbers` / `units` / `conditions` / `figure_ref` / `sample_size` /
`method_name` / `definition` / `quote_presence`。

**合格**：指明**去哪页哪段比对什么字符串**。
**不合格**：`"how": "已核对原文"`（无定位 = 不可复验）。

## 四、`human` 项的 `why` 怎么写

```json
{"ref": "K0009", "check": "causal_attribution",
 "why": "作者仅报告相关（associated with），未设掺杂梯度对照实验，无法从数据判定因果"}
```

`check` 取值：`causal_attribution` / `mechanism` / `generalization` / `novelty_claim` /
`cross_literature` / `optimality` / `value_judgment`。

**合格**：写清**为什么机器验不了**（设计缺失、需要跨文献、需语义判断）。
**不合格**：`"why": "需要人工判断"`（同义反复）。

## 五、`unverified` 的三种合法来源

| 来源 | 处置 |
|---|---|
| 摘要声称但正文无对应数据 | 记 `reason: "摘要 p1 声称 X，正文结果节未见对应数据"`；卡片 `main_findings` 仍可收（标 anchor=摘要页） |
| 图表数值无法读出（扫描/无文本层） | 记 `reason: "Fig. 2 为图像，数值不可读"`；相关 item `confidence=low` |
| 材料缺页 / 只提供部分章节 | 记 `reason: "p9 缺失，该断言源自被引文献，本文未见原文"` |

**铁律**：`unverified` 不是垃圾桶，是**诚实标记**。数量不宜超过 item 总数的 1/4；
若超过，说明材料可读性或你的定位有问题，需在 `status_reason` 说明。

## 六、完整性约束

| 约束 | 说明 |
|---|---|
| 每条 item 只在一桶 | `machine` ∪ `human` ∪ `unverified` = 全部 item，两两不交 |
| `ref` 用 item id | 如 `K0007`；卡片字段用 `card.<field>` |
| 计数自洽 | 三桶条目数之和 == item 数（+ 被拆分的 card 字段数） |
| `human` 不得为空 | 真实论文必有机制/外推判断；全 machine 说明没识别判断性断言 |
| `machine` 不得为空 | 全是 human 说明没提取可核对的事实 |

## 七、示例（合成片段）

item：
```json
{"id": "K0008",
 "claim": "N 掺杂样品在可见光 60 min 内降解 92% 的亚甲基蓝，显著高于未掺杂样品的 21%",
 "kind": "finding", "section_id": "S3.2", "anchor": "p7c1¶2",
 "evidence": {"quote": "the doped sample reached 92% degradation whereas the undoped sample reached only 21%", "figure_or_table": "Fig. 3b"},
 "verifiable": "machine", "confidence": "high",
 "conditions": ["lambda > 420 nm", "60 min", "50 mg catalyst", "10 mg/L MB"],
 "tags": ["photocatalysis", "doping"]}
```

拆分记录：
```json
"verification_split": {
 "machine": [
   {"ref": "K0008", "check": "numbers", "how": "对照 p7c1¶2 原文 'reached 92%' 与 'only 21%'"},
   {"ref": "K0008", "check": "conditions", "how": "对照同段 '60 min' 与 §2.2 的 lambda > 420 nm"}
 ],
 "human": [
   {"ref": "card.main_findings[0]", "check": "novelty_claim",
    "why": "作者称'显著高于'，但显著性是统计判断，需核对是否报告检验值"}
 ],
 "unverified": []
}
```

注意：**"显著高于"如果原文没给 p 值**，那么该措辞是作者的修辞，不是统计结论——
这类情形必须进 `human` 或 `unverified`，不许记成 `machine` 的数值事实。

## 八、拆分自检

1. 三桶齐、无 item 同时出现两处。
2. 每条 `machine` 有 `how` 且含页码/段锚。
3. 每条 `human` 有 `why` 且说明"为何机器验不了"。
4. 含"因为/导致/说明/证明"的 `claim` 已进 `human`。
5. 含数值的 `claim` 已进 `machine`（或已拆出数值条目）。
6. `unverified` 总量 ≤ item 数 1/4（超出需解释）。
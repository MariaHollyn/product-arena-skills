# 段级译法对照示例（示例 / illustrative）

> **本文件为格式与方法示意，材料为自拟合成片段，不是任何真实案例的答案，
> 也不含任何真实论文内容。** 正式评测案例由平台提供。

示例为一段自拟的双栏论文片段（光催化方向），演示 `source` / `translation` /
`basis` / `confidence` 四件套如何写，以及九项保留元素如何被守住。

---

## 例 1 · 普通正文段（`literal` + `term-locked`）

**原文**（p2c1¶1，逐字）
> The photocatalytic degradation of methylene blue (MB) was evaluated under visible-light irradiation (λ > 420 nm). Each catalyst (50 mg) was dispersed in 100 mL of a 10 mg·L⁻¹ MB aqueous solution. Prior to irradiation, the suspension was stirred for 30 min in the dark to establish adsorption–desorption equilibrium.

**译文**
> 亚甲基蓝（MB）的光催化降解在可见光照射（λ > 420 nm）条件下评价。各催化剂（50 mg）分散于 100 mL、10 mg·L⁻¹ 的亚甲基蓝水溶液中。光照前，悬浮液在暗处搅拌 30 min 以建立吸附–脱附平衡。

**basis**
> `term-locked+reordered`：photocatalytic degradation→光催化降解、methylene blue (MB)→亚甲基蓝（MB）均按术语表；英文被动句转中文"在……条件下评价"；数值 50 mg / 100 mL / 10 mg·L⁻¹ / 30 min 逐字保留，`mg·L⁻¹` 中间点写法照抄。

**confidence**: `high`

**守住的关系**：数值 4 处、单位 3 处（含 `mg·L⁻¹` 中间点）、缩写首现展开（MB）、
条件限定 `λ > 420 nm`、`Prior to` 的时间先后。

---

## 例 2 · 含否定与限定的结果段（高危）

**原文**（p4c2¶3，逐字）
> The undoped sample did not degrade MB appreciably within 60 min, whereas the doped sample reached 92% degradation. This suggests that doping, rather than surface area, dominates the activity, although the stability of the doped sample was not improved.

**译文**
> 未掺杂样品在 60 min 内未明显降解亚甲基蓝，而掺杂样品降解率达到 92%。这提示，主导活性的是掺杂而非比表面积，尽管掺杂样品的稳定性并未改善。

**basis**
> `literal+flagged`：`did not degrade … appreciably` 的否定与"appreciably"弱化均保留（"未明显降解"）；`whereas` 保持对照；`suggests` 译为"提示"（弱情态同级平移，未升为"证明"）；`rather than` 保持排除关系；`although … was not improved` 让步 + 否定保留；`This` 指前句整体对比结论，已入 uncertain。

**confidence**: `medium`

**uncertainties** 对应条目
```json
{"location": "p4c2¶3",
 "issue": "This 指向前句的对比结论；但也可理解为指 §4.1 的比表面积数据",
 "handling": "按最近先行词译为'这'，未指名具体所指对象",
 "needs_human": true}
```

**守住的关系**：否定（did not）· 弱化词（appreciably）· 对照（whereas）·
排除（rather than）· 让步（although）· 二次否定（not improved）· 数值 60 min / 92%。

**若译错会怎样**：`did not degrade appreciably` → "降解效果不佳"（否定弱化）；
`suggests` → "证明"（强度升级）；`rather than` → "以及"（排除关系丢失）——
三处都会让结论与原文不符。

---

## 例 3 · 公式段（`formula-kept`）

**原文**（p3c2¶2，逐字）
> The band gap was estimated from the Tauc plot using $(F(R)\cdot h\nu)^{2} = A(h\nu - E_{g})$, where $F(R)$ is the Kubelka–Munk function.

**译文**
> 带隙由 Tauc 图依据 $(F(R)\cdot h\nu)^{2} = A(h\nu - E_{g})$ 估算，其中 $F(R)$ 为 Kubelka–Munk 函数。

**basis**
> `formula-kept+term-locked`：公式原样保留（含 `h\nu`、`E_{g}` 下标与 `\cdot`）；band gap→带隙按术语表；Kubelka–Munk 为方法名，保留原文并保留连字符（en dash）。

**confidence**: `high`

**守住的关系**：公式结构、变量字形、方法名（专名不译）、连字符字形。

---

## 例 4 · 图表标题（`caption-kept-number`）

**原文**（p5c1¶1，逐字）
> Fig. 3. (a) XRD patterns of the undoped and doped samples. (b) Enlarged view of the (101) reflection.

**译文**
> 图 3. (a) 未掺杂与掺杂样品的 XRD 图谱。(b) (101) 衍射峰的放大图。

**basis**
> `caption-kept-number+term-locked`：标题文字译出，编号 `Fig. 3`→"图 3"（编号不变）；XRD 按术语表保留；晶面指数 `(101)` 原样保留。

**confidence**: `high`

**守住的关系**：图编号、子图标记 `(a)(b)`、晶面指数（不译、不改括号形状）。

---

## 例 5 · 跨栏接缝段（`joined-across`）

**原文**（p3c2¶4 + p4c1¶1，逐字拼接）
> … the apparent rate constant decreased from 0.021 to 0.004 min⁻¹ (p3c2¶4 末，句未完) / when the initial dye concentration was raised from 10 to 50 mg·L⁻¹ (p4c1¶1 首).

**译文**
> 当初始染料浓度由 10 mg·L⁻¹ 提高至 50 mg·L⁻¹ 时，表观速率常数由 0.021 min⁻¹ 降至 0.004 min⁻¹。

**basis**
> `joined-across+reordered`：p3c2 栏末句与 p4c1 右栏首行为同一句，已合并为一段；英文后置 when 从句前置为中文条件状语；数值 0.021 / 0.004 / 10 / 50 与单位 `min⁻¹` `mg·L⁻¹` 逐字保留。

**confidence**: `high`

**source_anchor**: `p3c2¶4+p4c1¶1`

**要点**：**双栏页的右栏首段是最大的漏段来源**。每页必查页末末段、
次页首段、右栏首段三处接缝。

---

## 反例（这些写法会直接扣分）

| 反例写法 | 问题 | 正确做法 |
|---|---|---|
| `"translation": "该研究探讨了光催化降解……"` | 是概述不是译文，且丢数值 | 逐段译全，数值逐字保留 |
| `"basis": "已翻译"` | 无依据，不可核验 | 写编码 + 具体依据 |
| `"source": "光催化降解在可见光下评价"` | `source` 栏被"整理"过，无法与原文对齐 | `source` 逐字照抄原文 |
| `"basis": "直译"` 但译文重排了语序 | 依据与事实矛盾 | 用 `reordered` 并说明重排了什么 |
| `"confidence": "high"` × 全部段落且 `uncertainties: []` | 没做存疑识别 | 真实翻译必有 ≥1 处指代/术语歧义 |
| `"final": "光催化降解"` 但正文有段落写"光催化分解" | 术语未回扫 | 回扫后统一，`note` 记"回扫修正 N 处" |
| 把 `up to 90%` 译为"90%" | 上限变确值（quantifier 失守） | "最高达 90%" |
| 把 `mg·L⁻¹` 译为 `mg/L` | 单位写法改写 | 照抄 `mg·L⁻¹`，或全篇统一且 `note` 说明 |
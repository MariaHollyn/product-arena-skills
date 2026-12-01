# 关系抽取判据

本文件解决「连得对」：关系类型、方向、适用条件必须与原文一致；
**不得把共现、综述转述、推测当直接证据**。

## 1 受控谓词表

| predicate | 语义 | 典型原文 | 方向 |
|---|---|---|---|
| `uses` | A 使用 B（方法/材料/仪器） | `A was analyzed by XPS` | A→B |
| `produces` | A 生成/合成 B | `sol-gel route produced N-TiO2` | A→B |
| `measures` | A 测量 B（方法→指标） | `UV-Vis measured degradation efficiency` | A→B |
| `improves` | A 提升 B（指标/性能） | `doping improved activity` | A→B |
| `reduces` | A 降低 B | `doping reduced band gap` | A→B |
| `outperforms` | A 优于 B | `X outperformed Y` | A→B |
| `compares_with` | A 与 B 对比（未判优劣） | `X was compared with Y` | 双向 |
| `supports` | A 支撑结论 B | `XPS supports the substitution model` | A→B |
| `contradicts` | A 与 B 相悖 | `our result contradicts [5]` | 双向 |
| `part_of` | A 是 B 的组成部分 | `N-doped TiO2 is a doped form of TiO2` | A→B |
| `applied_to` | 方法 A 用于任务 B | `sol-gel applied to coating` | A→B |
| `requires` | A 依赖条件 B | `activity requires visible light` | A→B |
| `reports` | A（文献/作者）报告 B | `Smith et al. reported ...` | A→B |
| `associated_with` | A 与 B 相关（弱） | `associated with` | 双向 |
| `causes` | A 导致 B（须原文明确因果） | `resulted in` / `led to` | A→B |
| `other:<原文动词>` | 词表外 | 保留原文动词 | 按原文 |

## 2 方向规则

- `improves` / `reduces` / `outperforms` / `causes` / `produces` /
  `measures` / `applied_to` / `requires`：**必须是 subject→object**，
  不可颠倒。颠倒即判错误（如 `metric improves treatment`）。
- `compares_with` / `contradicts` / `associated_with`：**双向**，
  `direction` 填 `bidirectional`，语义对称。
- `part_of`：**部分→整体**（`N-doped TiO2` part_of `TiO2`），
  不是整体→部分。

## 3 条件与限定（`conditions`）

原文出现下列任一项，**必须**进边的 `conditions`，否则该边被扩大适用范围：

| 类型 | 例 |
|---|---|
| 体系/环境 | `in vitro` / `in mice` / `under visible light` |
| 剂量/含量 | `3 wt%` / `10 mg/kg` |
| 温度/压力 | `at 25 C` / `1 atm` |
| 对照 | `compared with undoped` / `versus vehicle` |
| 时间 | `within 60 min` / `after 12 weeks` |
| 统计判据 | `p < 0.01`（可放 `note`，条件里写「significant at p<0.01」） |

**数值本身**（`92%`）应写进 `note` 或边证据，不要当条件；
条件写的是**适用范围**。

## 4 三层证据强度

| strength | 判据 | 可否建边 |
|---|---|---|
| `direct` | 原文明确陈述该关系，同方向、同条件 | ✅ |
| `inferred` | 需一步推理（比较两组数据得「优于」；由结论推机制） | ✅ 但须 `note` 说明推理 |
| `contextual` | 只支持「同时出现/同段讨论/主题相近」 | ❌ **不建边** |

`contextual` 的候选关系 → 进 `undetermined_relations`，写明
`why_undetermined`（如「原文仅同段提及，未陈述 X 对 Y 的作用」）。

## 5 共现陷阱（最常被抓）

| 原文 | 错误建边 | 正确做法 |
|---|---|---|
| `XPS and XRD were used` | `XPS supports N substitution`（无陈述） | 只建两条 `uses` 边（本文 uses XPS/XRD） |
| `Both N doping and visible absorption increased` | `N doping increases absorption` | 各建 `finding` 节点；**不建 X→Y 边**，进 `undetermined` |
| `A and B were both measured` | `A measures B` | 只建 `measures`（方法→指标） |

**判据**：原文必须有一个**关系动词**（`improves`/`uses`/`causes`/...）
把两者连起来，才建边。只有并列/罗列/同段出现 → 不建边。

## 6 综述转述陷阱

| 原文 | 正确建边 | 错误建边 |
|---|---|---|
| `Smith et al. reported that N doping narrows the band gap [5].` | `researcher(Smith et al.) reports finding(N doping narrows band gap)` | `N doping reduces band gap` 且 `strength: direct`（那是把转述当原始证据） |
| `Previous studies have shown X [5].` | `researcher(previous studies) reports finding(X)` | 把 X 标成本文的 `finding` 节点并直连本文方法 |

**规则**：转述只支撑「某人/某文献报告了某结论」，
不支撑「该结论为真」；后者需指向被引文献的原文（本案例通常没有）。

## 7 推测陷阱

| 原文 | 建边方式 |
|---|---|
| `We speculate that N introduces mid-gap states.` | 可建 `causes` 边但 `strength: inferred`，`note: "原文为 speculate 推测"` |
| `X may improve Y.` | 可建 `improves` 边 `strength: inferred`，`note` 保留 `may` |
| `Further work should examine X.` | **不建边**（未来工作） |

**不得**把 `may` / `suggest` / `speculate` 的表述建成 `direct` 边。

## 8 比较关系处理

- 原文明确 `X outperformed Y` → `outperforms`，`direct`。
- 原文只给两组数值（`92%` vs `48%`）未说优劣 → `outperforms`，`inferred`，
  `note: "由两组降解率推得，原文未直接陈述优劣"`。
- 原文 `X was compared with Y` 但未判优劣 → `compares_with`，`direct`，
  **不要**升级成 `outperforms`。

## 9 记录写法

```json
{"id":"E7","subject":"N2","predicate":"improves","object":"N6",
 "direction":"subject_to_object",
 "conditions":["visible light (lambda > 420 nm)","methylene blue","3 wt% N"],
 "evidence":{"paper_id":"10.xxxx/yyyy","location":"JATS p-011",
   "snippet":"The N-doped sample reached 92% degradation within 60 min, whereas
              the undoped sample reached 48% under the same conditions.",
   "strength":"inferred"},
 "note":"由两组降解率推得；原文未直说 outperforms，故 strength=inferred。"}
```

反例（不合格）：
```json
{"id":"E7","subject":"N2","predicate":"improves","object":"N6",
 "evidence":{"location":"Results","snippet":"The samples were tested.",
   "strength":"direct"}}
```
问题：①证据不支撑该关系；②位置不可定位；③把共现标成 direct。

## 10 判断不了怎么办

- 关系动词存在但方向歧义 → 取原文语序方向，`note` 说明；
  仍不明 → **不建边**，进 `undetermined_relations`。
- 只能判到 `contextual` → **不建边**，进 `undetermined_relations`。
- 条件缺失且无法从上下文补 → 建边但 `note` 标「条件未在原文明确」，
  进 `uncertainties`。
- 一篇文章内部自相矛盾 → 两条边都建（各自证据），进 `conflicts`。
- 判断不了该不该建边 → **不建**。缺一条边只是图谱小，
  建错一条边会被判「连得对」失败。
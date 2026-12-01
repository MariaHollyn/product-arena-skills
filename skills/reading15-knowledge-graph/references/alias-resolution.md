# 实体对齐判据（别名 / 缩写 / 同名冲突）

本文件解决「对得齐」：别名、缩写、大小写、全称/简称、同名冲突要处理正确——
**不产生重复节点，也不错误合并**。

## 1 三级判定

对每一对候选实体（同篇内或跨篇），判 `merge` / `uncertain` / `distinct`。

| 判定 | 判据（满足任一） | 动作 |
|---|---|---|
| `merge` | 同 `paper_id` 内，仅大小写/连字符/空格差异（`N-doped TiO2` vs `N doped TiO2`） | 合并 |
| `merge` | 文中明示 `全称 (缩写)` 定义 | 合并，缩写进 aliases |
| `merge` | 跨篇同名 + 同 DOI / 同作者 + 同类型 + 同上下文 | 合并 |
| `uncertain` | 缩写未在文中定义，但上下文强烈暗示同一 | **不合并**，记候选对 |
| `uncertain` | 中英文名语义对应但无明示对应证据 | **不合并** |
| `distinct` | 同缩写指不同对象（跨篇） | 保留两节点，记冲突 |
| `distinct` | 同名不同人（单位/主题不同） | 保留两节点 |
| `distinct` | 通用类名 vs 具体实例（`doped TiO2` vs `N-doped TiO2`） | 两节点 + `part_of` 边 |

## 2 误并红线（命中任一即禁止合并）

1. **跨篇同名但不同 DOI/不同体系**：`TiO2` 在两篇里是不同样品（不同制备、
   不同批次）→ 两节点。跨篇同一实体需有**额外证据**（同一作者、同一定义、
   明确引用同一材料）。
2. **缩写同形不同义**：`P25` 一篇指材料、另一篇指样品编号/页码 → 两节点。
3. **同姓作者不同人**：单位不同、研究主题不同、年份差大 → 两节点。
4. **类名 vs 实例**：`doped TiO2` 与 `N-doped TiO2` → 两节点 + `part_of`。
5. **数值型标签**：`sample 3` 在两篇是不同样品 → 两节点。
6. **方法 vs 其结果样品**：`sol-gel`（method）与 `sol-gel TiO2`（material）→ 两节点。
7. **指标 vs 数值**：`degradation efficiency`（metric）与 `92%`（不是实体）→ 只建 metric。
8. **合并后会出现自相矛盾的关系**（如同一节点既 `improves` 又 `reduces` 同一指标
   且无不同条件）—— 这是误并信号。

> **误并比重复节点严重得多**：重复节点只是图大一点；
> 误并会让两篇论文的证据串在一起，直接判「对得齐」失败。

## 3 `merge` 的四要素依据

`alias_record.basis` 必须包含：

```
① 判定依据（哪条规则命中：大小写差异 / 明示缩写定义 / 跨篇同名同 DOI）
② 证据锚点（具体 location + snippet 关键片段）
③ 置信度 high/medium/low
④ 保留理由（为何选这个 canonical_name / canonical_id）
```

正例：
```
"同篇 JATS p-003 明示定义 `Nitrogen-doped TiO2 (N-TiO2)`，两写法为同一材料；
 canonical 取全称 `Nitrogen-doped TiO2`（首次出现且最完整），
 `N-TiO2`、`N doped TiO2` 进 aliases。confidence: high。"
```

反例（不合格）：`"两个名字看起来一样，合并了。"` ——无依据、无锚点。

## 4 跨篇同名冲突处置

两篇论文都出现同名实体，但可能不是同一对象：

| 情形 | 处置 |
|---|---|
| 同名 + 同作者 + 明确引用同一材料 | `merge`，两篇锚点都挂上 |
| 同名 + 不同作者 + 不同制备条件 | `distinct`，两节点，`alias_record` 记 `keep_distinct` |
| 同名 + 一个是「本文材料」一个是「文献中的材料」 | `distinct`，两节点 + `reports` 边 |
| 缩写同名但全称不同 | `distinct`，各自展开（若文中给了全称），`uncertainties` 记冲突 |
| 判断不了 | `uncertain`，**不合并**，两节点都保留 |

`conflicts[]` 记录：
```json
{"conflict_id":"C2","node_ids":["N4","N12"],"edge_ids":[],
 "description":"两篇均使用 `P25`，但第一篇指 Degussa P25 基准材料，
   第二篇指自制的第 25 号样品；缩写同形不同义。",
 "resolution":"保留两个节点（keep_distinct），不合并；在第一篇节点 note 标注
   基准材料，第二篇标注样品编号。"}
```

## 5 别名清单的维护

- `canonical_name`：取**文中定义处的完整写法**（缩写未展开则取缩写本身）。
- `aliases`：文中实际出现的其他写法（原文形态，不规范化、不改大小写）。
- **不要**把领域常识同义词塞进 aliases（`titania` 若不是文中出现，不列入）。
- 跨篇别名：同一节点可挂多篇锚点，`aliases` 取并集（保留各篇原写法）。

## 6 对齐与粒度的分工

| 问题 | 走哪条规则 |
|---|---|
| 两个名字是不是同一对象？ | 本文件（对齐） |
| 一个对象要不要拆成两个节点？ | `references/entity-extraction.md` 第 3 节（粒度） |
| 合并后关系要不要重定向？ | 合并后所有指向被并节点的边**重定向到 canonical**，边 id 不变 |

**合并后的边处理**：把 `subject`/`object` 里的被并 id 替换为 canonical id；
若替换后出现**完全重复的边**（同 subject/predicate/object/conditions），
合并为一条并把证据追加到 `evidence`（保留原 id，`update_record` 记 `merged`）。

## 7 判断不了怎么办

- 拿不准是否同一对象 → **不合并**（两节点 + `uncertain`），进 `uncertainties`。
- 拿不准该用哪个名字做 canonical → 取**首次出现**的写法（通常也是定义处）。
- 合并后关系出现矛盾 → 说明可能是误并，**撤销合并**，改 `distinct`。
- 中英文名对应无外部证据 → `uncertain`，不合并，`uncertainties` 记
  「中英文题名/材料名语义对应，但原文无明示对应，未合并」。
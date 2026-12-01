# Bohrium Product-Arena · Skill 作品集

本仓库是 Bohrium Playground「科学骑士大师赛」product-arena 赛道 5 道阅读类赛题
（阅读01 / 阅读03 / 阅读10 / 阅读14 / 阅读15）的参赛 Skill 作品集。

每个子目录就是对应赛题提交包中 `outputs/` 安装树的完整副本——也就是评测时被安装到
`/skills/weekly-skill` 的那份内容，未做任何删减。

评审可直接从下表点进对应目录；无需登录即可查看。

| 赛题 | 目录 | 作品内容 |
|---|---|---|
| 阅读01｜文献文档解析 | [`skills/reading01-pdf-parse/`](skills/reading01-pdf-parse/) | PDF document parsing and structure recovery |
| 阅读03｜文献翻译 | [`skills/reading03-translation/`](skills/reading03-translation/) | Evidence-anchored bilingual literature translation |
| 阅读10｜文献总结与结构化笔记 | [`skills/reading10-notes/`](skills/reading10-notes/) | Structured reading notes with section anchoring |
| 阅读14｜Nanopublication | [`skills/reading14-nanopub/`](skills/reading14-nanopub/) | Nanopublication assembly with evidence binding |
| 阅读15｜文献知识图谱 | [`skills/reading15-knowledge-graph/`](skills/reading15-knowledge-graph/) | Literature knowledge graph construction |

## 目录约定

每个 `skills/<slug>/` 下：

- `SKILL.md` —— Skill 本体（YAML frontmatter：name / description，正文为流程规范）
- `references/*.md` —— 流程中按需查阅的方法说明
- `src/*.py` —— 交付前自检脚本（结构自检 + 守恒审计），不生成答案
- `examples/` —— 最小调用示例（输入、调用方式、示意输出，均已标注为示例）
- `results/` —— 自检清单等运行产物

## 说明

- 这些 Skill 是**流程规范**：正文由 Agent 按输入材料逐段产出，脚本只做交付前校验，
  不预置、不伪造任何案例答案。
- 示例输出均标明为示例，不代表平台正式案例结果。

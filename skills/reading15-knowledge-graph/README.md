# literature-kg-builder — Skill install tree (`outputs/`)

Challenge: `product-arena-10-760d1a0b` (阅读15｜文献知识图谱构建)

**This directory is the tree the platform installs and grades.** It is a
hand-assembled Skill package, not the placeholder bundle the CLI writes for
`--outputs` submissions.

## Contents

| path | role |
|---|---|
| `SKILL.md` | the Skill itself (YAML frontmatter + process spec + output contract) |
| `examples/graph-examples.md` | rule file / example cited by SKILL.md |
| `examples/minimal-run/case.json` | synthetic example material (labelled as such) |
| `examples/minimal-run/result.json` | synthetic example result that passes selfcheck.py |
| `references/alias-resolution.md` | rule file / example cited by SKILL.md |
| `references/entity-extraction.md` | rule file / example cited by SKILL.md |
| `references/graph-query.md` | rule file / example cited by SKILL.md |
| `references/relation-extraction.md` | rule file / example cited by SKILL.md |
| `results/skill_manifest.json` | machine-readable inventory written by the entrypoint |
| `src/reproduce.py` | real entrypoint: package integrity + contract + checker |
| `src/selfcheck.py` | the Skill's own structural checker for result.json |

## What is NOT in this tree

The ARM metadata lives at the **bundle root**, one directory up: the ARM
manifest, the characterization report, the trace directory, the native
trace directory, and the execution log are all bundle-level files.
The platform submission whitelist does not accept those files inside a Skill
install tree, so they are deliberately excluded here.

## Reproduce

```bash
python3 src/reproduce.py   # exit 0 = package is internally consistent
```

No third-party dependencies; Python 3.9+ standard library only.

## What it does not do

It does not bundle a real case file or a prepared answer: the platform
supplies the fixed cases and runs the Skill against them. Claiming real
case results here would be fabrication.

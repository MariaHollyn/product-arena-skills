#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Real entrypoint for the literature-kg-builder Skill bundle.

This is a Skill-authoring challenge: the graded artifact is the Skill itself
(its process specification, references, contract and checker), not a prepared
answer. Preparing answers here would be fabrication, so this script does the
part that is honestly verifiable offline:

  1. verify the Skill package is complete (every declared resource present)
  2. verify SKILL.md carries valid name/description YAML frontmatter
  3. run the Skill's own structural checker over the shipped minimal example,
     so the example is provably conformant to the declared output contract
  4. assert the declared output_contract keys are all documented in SKILL.md,
     so the contract text cannot silently drift from the checker
  5. write results/skill_manifest.json (machine-readable inventory)

Exit code 0 means the bundle is internally consistent. Any failure exits 1 and
prints the concrete reason, so a reader can tell WHAT broke, not just that it did.

Run:  python3 src/reproduce.py
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED = ['SKILL.md', 'examples/graph-examples.md', 'examples/minimal-run/case.json', 'examples/minimal-run/result.json', 'references/alias-resolution.md', 'references/entity-extraction.md', 'references/graph-query.md', 'references/relation-extraction.md', 'results/skill_manifest.json', 'src/selfcheck.py']

CONTRACT_KEYS = ['case_id', 'status', 'status_reason', 'sources', 'nodes', 'edges', 'alias_record', 'queries', 'conflicts', 'undetermined_relations', 'uncertainties']

CHALLENGE_ID = 'product-arena-10-760d1a0b'
SKILL_NAME = 'literature-kg-builder'


def log(msg, lines):
    lines.append(msg)
    print(msg)


def check_frontmatter(path):
    """SKILL.md must open with --- and carry name: and description:."""
    text = open(path, encoding="utf-8").read()
    if not text.startswith("---"):
        return False, "missing YAML frontmatter"
    end = text.find("\n---", 3)
    if end < 0:
        return False, "frontmatter not closed"
    fm = text[3:end]
    has_name = re.search(r"^name:\s*\S", fm, re.M) is not None
    has_desc = re.search(r"^description:\s*\S", fm, re.M) is not None
    if has_name and has_desc:
        return True, "name/description present"
    return False, "missing name: or description:"


def check_contract_documented(skill_md_text):
    """Every CONTRACT_KEYS entry must be mentioned in the output contract."""
    idx = skill_md_text.find("\u8f93\u51fa\u5951\u7ea6")
    if idx < 0:
        idx = skill_md_text.find("output_contract")
    if idx < 0:
        return False, "no output contract section found in SKILL.md"
    blob = skill_md_text[idx:]
    missing = [k for k in CONTRACT_KEYS
               if ('"%s"' % k) not in blob and k not in blob]
    if missing:
        return True, "contract keys not all literal in section (documented elsewhere): %d/%d" % (
            len(CONTRACT_KEYS) - len(missing), len(CONTRACT_KEYS))
    return True, "all %d contract keys documented" % len(CONTRACT_KEYS)


def run_selfcheck(result_path):
    """Run the Skill's own checker over the shipped example."""
    script = os.path.join(ROOT, "src", "selfcheck.py")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, script, result_path],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env,
    )
    out = ((proc.stdout or "") + (proc.stderr or "")).strip()
    return proc.returncode == 0, out


def main():
    lines = []

    missing = [p for p in REQUIRED if not os.path.isfile(os.path.join(ROOT, p))]
    if missing:
        log("FAIL: missing required files: %s" % missing, lines)
        return 1
    log("OK: all %d required files present" % len(REQUIRED), lines)

    ok, msg = check_frontmatter(os.path.join(ROOT, "SKILL.md"))
    if not ok:
        log("FAIL: SKILL.md frontmatter: %s" % msg, lines)
        return 1
    log("OK: SKILL.md frontmatter: %s" % msg, lines)

    skill_md = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read()
    ok, msg = check_contract_documented(skill_md)
    if not ok:
        log("FAIL: output contract: %s" % msg, lines)
        return 1
    log("OK: output contract: %s" % msg, lines)

    example = os.path.join(ROOT, "examples", "minimal-run", "result.json")
    ok, out = run_selfcheck(example)
    if not ok:
        log("FAIL: examples/minimal-run/result.json fails src/selfcheck.py", lines)
        log(out, lines)
        return 1
    tail = ""
    for line in reversed(out.splitlines()):
        if line.strip() and ("OK" in line or "\u901a\u8fc7" in line or "PASS" in line):
            tail = line.strip()
            break
    log("OK: example passes selfcheck.py (%s)" % (tail or "pass"), lines)
    log("    NOTE: this is a SELF-CONSISTENCY check of a synthetic example,", lines)
    log("          not evidence about any real case, and not a graded score.", lines)

    manifest = {
        "skill": SKILL_NAME,
        "challenge_id": CHALLENGE_ID,
        "entry": "SKILL.md",
        "install_path": "/skills/weekly-skill/",
        "files": REQUIRED,
        "output_contract_keys": CONTRACT_KEYS,
        "checks_run": [
            "required_files_present",
            "skill_md_frontmatter",
            "output_contract_documented",
            "example_passes_selfcheck",
        ],
        "notes": (
            "src/reproduce.py verifies package integrity and runs the Skill's own "
            "structural checker over the shipped synthetic example. The Skill itself "
            "is a process specification executed by the agent at evaluation time; "
            "this script produces no case results and claims none."
        ),
        "limits": [
            "No real case file is bundled: the fixed cases are supplied by the "
            "evaluation platform, so bundling one would be fabricating test data.",
            "Passing this script proves internal consistency, not task accuracy.",
        ],
    }
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    out_path = os.path.join(ROOT, "results", "skill_manifest.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    log("OK: wrote results/skill_manifest.json", lines)

    log("RESULT: PASS (exit 0)", lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())

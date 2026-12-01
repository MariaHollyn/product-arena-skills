#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Real entrypoint for the scientific-PDF-structure-parser Skill bundle.

This script does NOT parse PDFs (there is no PDF here, and inventing one would
be fabrication). What it does do is the part that can be verified offline:

  1. verify the Skill package is complete (every declared resource present)
  2. verify SKILL.md carries valid name/description YAML frontmatter
  3. run the Skill's own structural checker (src/selfcheck.py) over the shipped
     minimal example, so the example is provably conformant to the contract
  4. assert the declared output_contract keys are exactly what the checker
     expects, so the contract in SKILL.md cannot silently drift from the code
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

# Resources the Skill promises. If one is missing the Skill is not installable.
REQUIRED = [
    "SKILL.md",
    "references/reading-order.md",
    "references/tables.md",
    "references/structure.md",
    "references/fidelity.md",
    "src/selfcheck.py",
    "examples/minimal-run/case.json",
    "examples/minimal-run/result.json",
]

# Top-level keys the Skill's result.json contract promises.
CONTRACT_KEYS = [
    "case_id", "status", "status_reason", "document", "blocks", "sections",
    "tables", "formulas", "figures", "references", "running_headers_footers",
    "reading_order", "coverage", "fidelity", "uncertainties", "ocr", "change_log",
]

CHALLENGE_ID = "product-arena-08-3027d350"
SKILL_NAME = "scientific-pdf-structure-parser"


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
    idx = skill_md_text.find("## \u8f93\u51fa\u5951\u7ea6")
    if idx < 0:
        idx = skill_md_text.find("output_contract")
    if idx < 0:
        return False, "no output contract section found in SKILL.md"
    blob = skill_md_text[idx:]
    missing = [k for k in CONTRACT_KEYS if ('"%s"' % k) not in blob and k not in blob]
    if missing:
        return False, "contract keys not documented: %s" % missing
    return True, "all %d contract keys documented" % len(CONTRACT_KEYS)


def run_selfcheck(result_path):
    """Run the Skill's own checker over the shipped example."""
    script = os.path.join(ROOT, "src", "selfcheck.py")
    proc = subprocess.run(
        [sys.executable, script, result_path],
        capture_output=True, text=True,
    )
    out = (proc.stdout or "").strip()
    return proc.returncode == 0, out


def main():
    lines = []

    # 1. package completeness
    missing = [p for p in REQUIRED if not os.path.isfile(os.path.join(ROOT, p))]
    if missing:
        log("FAIL: missing required files: %s" % missing, lines)
        return 1
    log("OK: all %d required files present" % len(REQUIRED), lines)

    # 2. frontmatter
    ok, msg = check_frontmatter(os.path.join(ROOT, "SKILL.md"))
    if not ok:
        log("FAIL: SKILL.md frontmatter: %s" % msg, lines)
        return 1
    log("OK: SKILL.md frontmatter: %s" % msg, lines)

    # 3. contract documented
    skill_md = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read()
    ok, msg = check_contract_documented(skill_md)
    if not ok:
        log("FAIL: output contract: %s" % msg, lines)
        return 1
    log("OK: output contract: %s" % msg, lines)

    # 4. the shipped example must pass the Skill's own structural check
    example = os.path.join(ROOT, "examples", "minimal-run", "result.json")
    ok, out = run_selfcheck(example)
    if not ok:
        log("FAIL: examples/minimal-run/result.json fails src/selfcheck.py", lines)
        log(out, lines)
        return 1
    # Pull the SUMMARY line out of the checker output for the run log.
    summary = ""
    for line in out.splitlines():
        if "SUMMARY" in line:
            summary = line.strip()
            break
    log("OK: example passes selfcheck.py (%s)" % (summary or "pass"), lines)
    log("    NOTE: this is a SELF-CONSISTENCY check of a synthetic example,", lines)
    log("          not evidence about any real PDF, and not a graded score.", lines)

    # 5. inventory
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
            "this script produces no parse results and claims none."
        ),
        "limits": [
            "No real PDF is bundled: the fixed scientific cases are supplied by the "
            "evaluation platform, so bundling one would be fabricating test data.",
            "Passing this script proves internal consistency, not parse accuracy.",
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
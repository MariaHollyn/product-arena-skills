#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Structural self-check for a scientific-PDF-parse result.json.

Pure standard library. Validates SHAPE and INTERNAL CONSISTENCY only:
it never generates content, never judges quality, never reparses the PDF,
and never "fixes" the data. Exit code 0 = pass (warnings allowed), 1 = fail.

Usage:
    python3 src/selfcheck.py /app/output/result.json
    python3 src/selfcheck.py --strict /app/output/result.json   # warnings fail too
"""
import json
import os
import re
import sys

KINDS = {"heading", "paragraph", "caption", "footnote",
         "reference_entry", "formula", "table"}
CONF = {"high", "medium", "low"}
STATUS = {"success", "partial", "unable"}
# Contract keys the platform may name differently; presence of ANY alias counts.
ALIASES = {
    "document": ("document", "metadata", "doc", "info", "paper"),
    "blocks": ("blocks", "text_blocks", "elements", "layout_blocks"),
    "sections": ("sections", "outline", "headings", "toc"),
    "tables": ("tables", "table_list", "table_structures"),
    "formulas": ("formulas", "equations", "math"),
    "references": ("references", "refs", "bibliography"),
    "reading_order": ("reading_order", "order", "layout_analysis", "column_order"),
    "fidelity": ("fidelity", "uncertainty", "uncertainties", "issues", "flags"),
    "coverage": ("coverage", "stats", "summary_counts"),
}
REQUIRED_ROLES = ("document", "blocks", "reading_order")
ID_RE = re.compile(r"^p(\d{2})-b(\d{3})$")


def sanitize(text):
    """Characters that break JSON consumers downstream."""
    if not isinstance(text, str):
        return text
    bad = []
    for ch in text:
        o = ord(ch)
        if 0xE000 <= o <= 0xF8FF:
            bad.append("U+%04X(private-use)" % o)
        elif ch in ("\u200b", "\u200c", "\u200d", "\ufeff", "\u00ad"):
            bad.append("U+%04X(zero/soft)" % o)
    return bad


class Checker(object):
    def __init__(self):
        self.errors = []
        self.warns = []
        self.notes = []

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warns.append(msg)

    def note(self, msg):
        self.notes.append(msg)

    # ---------- helpers ----------
    def pick(self, data, role):
        """Return (key, value) for the first alias present, else (None, None)."""
        for k in ALIASES.get(role, (role,)):
            if k in data:
                return k, data[k]
        return None, None

    def is_num(self, v):
        return isinstance(v, (int, float)) and not isinstance(v, bool)

    def is_str(self, v):
        return isinstance(v, str)

    # ---------- top level ----------
    def check_top(self, d):
        if not isinstance(d, dict):
            self.err("root is not a JSON object")
            return
        if "case_id" not in d:
            self.err("missing case_id at top level")
        elif not self.is_str(d["case_id"]) or not d["case_id"].strip():
            self.err("case_id must be a non-empty string")
        st = d.get("status")
        if st not in STATUS:
            self.err("status must be one of %s, got %r" % (sorted(STATUS), st))
        reason = d.get("status_reason")
        if st in ("partial", "unable"):
            if not self.is_str(reason) or len(reason.strip()) < 8:
                self.err("status_reason must explain a %r result (>=8 chars)" % st)
            else:
                self.note("status=%s, reason given" % st)
        for role in REQUIRED_ROLES:
            key, val = self.pick(d, role)
            if key is None:
                self.err("missing %r (tried aliases %s)" % (role, list(ALIASES[role])))
        for role in ALIASES:
            key, val = self.pick(d, role)
            if key is not None and val is None:
                self.warn("key %r present but null" % key)

    # ---------- document ----------
    def check_document(self, d):
        key, doc = self.pick(d, "document")
        if doc is None:
            return
        if not isinstance(doc, dict):
            self.err("%s must be an object" % key)
            return
        for f in ("title", "language", "pages_total"):
            if f not in doc:
                self.warn("document.%s missing" % f)
        if self.is_str(doc.get("title")) and not doc["title"].strip():
            self.warn("document.title is empty")
        if "pages_total" in doc and not (isinstance(doc["pages_total"], int)
                                        and doc["pages_total"] >= 1):
            self.err("document.pages_total must be a positive int")
        if "authors" in doc and not isinstance(doc["authors"], list):
            self.err("document.authors must be a list")
        if "page_label_map" in doc:
            for i, m in enumerate(doc["page_label_map"] or []):
                if not isinstance(m, dict) or "pdf_page" not in m:
                    self.err("document.page_label_map[%d] needs pdf_page" % i)
        src = doc.get("source")
        if isinstance(src, dict) and "file" in src:
            f = src["file"]
            if self.is_str(f) and re.match(r"^[A-Za-z]:[\\/]", f):
                self.err("document.source.file must not be an absolute Windows path")
        self.note("document: %r, pages=%s" % (doc.get("title", ""), doc.get("pages_total")))

    # ---------- blocks ----------
    def check_blocks(self, d):
        key, blocks = self.pick(d, "blocks")
        if blocks is None:
            return []
        if not isinstance(blocks, list):
            self.err("%s must be a list" % key)
            return []
        if not blocks:
            self.err("%s is empty (a parse result needs at least one block)" % key)
            return []
        ids, orders = set(), []
        boxes = set()
        for i, b in enumerate(blocks):
            tag = "%s[%d]" % (key, i)
            if not isinstance(b, dict):
                self.err("%s is not an object" % tag)
                continue
            bid = b.get("block_id")
            if not self.is_str(bid) or not bid:
                self.err("%s.block_id missing" % tag)
            elif bid in ids:
                self.err("duplicate block_id %r" % bid)
            else:
                ids.add(bid)
                m = ID_RE.match(bid)
                if not m:
                    self.warn("%s.block_id %r not of form pNN-bNNN" % (tag, bid))
                elif "page" in b and isinstance(b["page"], int) and int(m.group(1)) != b["page"]:
                    self.err("%s.block_id %r disagrees with page %r" % (tag, bid, b["page"]))
            if "page" not in b:
                self.err("%s.page missing" % tag)
            elif not (isinstance(b["page"], int) and b["page"] >= 1):
                self.err("%s.page must be a positive int" % tag)
            reg = b.get("region")
            if reg is None:
                self.err("%s.region missing" % tag)
            elif not (isinstance(reg, (list, tuple)) and len(reg) == 4
                      and all(self.is_num(x) for x in reg)):
                self.err("%s.region must be 4 numbers [x0,y0,x1,y1]" % tag)
            else:
                x0, y0, x1, y1 = reg
                if x0 >= x1 or y0 >= y1:
                    self.err("%s.region must satisfy x0<x1 and y0<y1, got %r" % (tag, reg))
                if x0 <= 0 and y0 <= 0 and x1 <= 0 and y1 <= 0:
                    self.err("%s.region is all-zero (no anchor)" % tag)
                t = tuple(round(float(v), 2) for v in reg)
                if t in boxes:
                    self.warn("%s.region duplicates another block's bbox %r" % (tag, t))
                boxes.add(t)
            kind = b.get("kind")
            if kind not in KINDS:
                self.err("%s.kind must be one of %s, got %r" % (tag, sorted(KINDS), kind))
            if "text" not in b:
                self.err("%s.text missing" % tag)
            elif not self.is_str(b["text"]):
                self.err("%s.text must be a string" % tag)
            if kind == "heading":
                if not isinstance(b.get("level"), int) or b["level"] < 1:
                    self.err("%s is a heading but has no positive int level" % tag)
            if kind == "caption" and not b.get("ref_id"):
                self.warn("%s is a caption without ref_id" % tag)
            if "confidence" in b and b["confidence"] not in CONF:
                self.err("%s.confidence must be one of %s" % (tag, sorted(CONF)))
            if "order" in b:
                if not isinstance(b["order"], int):
                    self.err("%s.order must be an int" % tag)
                else:
                    orders.append(b["order"])
            bad = sanitize(b.get("text"))
            if bad:
                self.warn("%s.text contains raw control/unreadable chars %s"
                          % (tag, sorted(set(bad))[:3]))
                if not b.get("unreadable") and b.get("confidence") != "low":
                    self.warn("%s.text has private-use chars but is not marked unreadable/low"
                              % tag)
        if orders:
            if len(set(orders)) != len(orders):
                self.err("blocks[].order has duplicates")
            if min(orders) != 1:
                self.warn("blocks[].order starts at %d, expected 1" % min(orders))
            if max(orders) != len(orders):
                self.warn("blocks[].order is not contiguous 1..%d (max=%d)"
                          % (len(orders), max(orders)))
        self.note("blocks: %d, pages=%s" % (len(blocks),
                  sorted({b.get("page") for b in blocks if isinstance(b.get("page"), int)})))
        return blocks

    # ---------- reading order ----------
    def check_reading_order(self, d, blocks):
        key, ro = self.pick(d, "reading_order")
        if ro is None:
            return
        if not isinstance(ro, dict):
            self.err("%s must be an object" % key)
            return
        pages = ro.get("pages")
        if not isinstance(pages, list) or not pages:
            self.err("%s.pages must be a non-empty list (it is the evidence for order)"
                     % key)
        else:
            block_pages = {b.get("page") for b in blocks if isinstance(b, dict)}
            explained = set()
            for i, p in enumerate(pages):
                tag = "%s.pages[%d]" % (key, i)
                if not isinstance(p, dict):
                    self.err("%s is not an object" % tag)
                    continue
                pg = p.get("page")
                if not isinstance(pg, int) or pg < 1:
                    self.err("%s.page must be a positive int" % tag)
                    continue
                explained.add(pg)
                cols = p.get("columns")
                if not isinstance(cols, int) or cols < 1:
                    self.err("%s.columns must be a positive int" % tag)
                elif cols > 1 and not p.get("gutter_x"):
                    self.err("%s declares %d columns but no gutter_x" % (tag, cols))
                if not p.get("order_rule") and not ro.get("rule"):
                    self.warn("%s has no order_rule and %s.rule is empty" % (tag, key))
                sb = p.get("spanning_block_ids") or []
                if not isinstance(sb, list):
                    self.err("%s.spanning_block_ids must be a list" % tag)
            missing = sorted(block_pages - explained)
            if missing:
                self.warn("%s.pages does not explain page(s) %s" % (key, missing))
        cp = ro.get("cross_page")
        if cp is not None and not isinstance(cp, list):
            self.err("%s.cross_page must be a list" % key)
        if ro.get("rule") is not None and not self.is_str(ro["rule"]):
            self.err("%s.rule must be a string" % key)

    # ---------- sections ----------
    def check_sections(self, d, blocks):
        ids = {b.get("block_id") for b in blocks if isinstance(b, dict)}
        key, secs = self.pick(d, "sections")
        if secs is None:
            return
        if not isinstance(secs, list):
            self.err("%s must be a list" % key)
            return
        seen = set()
        for i, s in enumerate(secs):
            tag = "%s[%d]" % (key, i)
            if not isinstance(s, dict):
                self.err("%s is not an object" % tag)
                continue
            sid = s.get("section_id")
            if not self.is_str(sid) or not sid:
                self.err("%s.section_id missing" % tag)
            elif sid in seen:
                self.err("duplicate section_id %r" % sid)
            else:
                seen.add(sid)
            if not self.is_str(s.get("title")) or not s.get("title").strip():
                self.err("%s.title missing/empty" % tag)
            lv = s.get("level")
            if not isinstance(lv, int) or lv < 1:
                self.err("%s.level must be a positive int" % tag)
            hb = s.get("heading_block_id")
            if hb is None:
                self.warn("%s has no heading_block_id (no source anchor)" % tag)
            elif hb not in ids:
                self.err("%s.heading_block_id %r not found in blocks" % (tag, hb))
            ps, pe = s.get("page_start"), s.get("page_end")
            for nm, v in (("page_start", ps), ("page_end", pe)):
                if v is not None and not (isinstance(v, int) and v >= 1):
                    self.err("%s.%s must be a positive int" % (tag, nm))
            if isinstance(ps, int) and isinstance(pe, int) and pe < ps:
                self.err("%s.page_end < page_start" % tag)
        self.note("sections: %d" % len(secs))

    # ---------- tables ----------
    def check_tables(self, d, blocks):
        ids = {b.get("block_id") for b in blocks if isinstance(b, dict)}
        key, tables = self.pick(d, "tables")
        if tables is None:
            return
        if not isinstance(tables, list):
            self.err("%s must be a list" % key)
            return
        tid_seen = set()
        for i, t in enumerate(tables):
            tag = "%s[%d]" % (key, i)
            if not isinstance(t, dict):
                self.err("%s is not an object" % tag)
                continue
            tid = t.get("table_id")
            if not self.is_str(tid) or not tid:
                self.err("%s.table_id missing" % tag)
            elif tid in tid_seen:
                self.err("duplicate table_id %r" % tid)
            else:
                tid_seen.add(tid)
            cbid = t.get("caption_block_id")
            if cbid is not None and cbid not in ids:
                self.err("%s.caption_block_id %r not found in blocks" % (tag, cbid))
            rows, cols = t.get("rows"), t.get("cols")
            cells = t.get("cells")
            if not isinstance(cells, list):
                if t.get("caption") and cells is None:
                    self.warn("%s has caption but no cells (image table?) - must be "
                              "explained in fidelity" % tag)
                    continue
                self.err("%s.cells must be a list" % tag)
                continue
            if not cells and rows in (0, None) and cols in (0, None):
                # Documented degradation: table body is a picture, structure not
                # recoverable. Allowed, but cross-checked in check_image_tables().
                if not t.get("caption"):
                    self.err("%s has no cells and no caption (nothing to anchor it)" % tag)
                continue
            if not (isinstance(rows, int) and isinstance(cols, int)
                    and rows >= 1 and cols >= 1):
                self.err("%s.rows/cols must be positive ints" % tag)
                continue
            grid = [[0] * cols for _ in range(rows)]
            for j, c in enumerate(cells):
                ct = "%s.cells[%d]" % (tag, j)
                if not isinstance(c, dict):
                    self.err("%s is not an object" % ct)
                    continue
                r, cc = c.get("row"), c.get("col")
                rs, cs = c.get("rowspan", 1), c.get("colspan", 1)
                for nm, v in (("row", r), ("col", cc), ("rowspan", rs), ("colspan", cs)):
                    if not isinstance(v, int) or v < 0:
                        self.err("%s.%s must be a non-negative int" % (ct, nm))
                if isinstance(r, int) and isinstance(cc, int) and isinstance(rs, int) \
                        and isinstance(cs, int):
                    if rs < 1 or cs < 1:
                        self.err("%s rowspan/colspan must be >=1" % ct)
                    if r + rs > rows or cc + cs > cols:
                        self.err("%s exceeds grid (%dx%d)" % (ct, rows, cols))
                    else:
                        for rr in range(r, r + rs):
                            for cx in range(cc, cc + cs):
                                grid[rr][cx] += 1
                    if "text" not in c:
                        self.err("%s.text missing" % ct)
                if "cell_confidence" not in c and "confidence" in c:
                    pass
            bad = [(rr, cx) for rr in range(rows) for cx in range(cols)
                   if grid[rr][cx] != 1]
            if bad:
                self.err("%s: cells do not tile the grid exactly once; %d cell(s) "
                         "uncovered/overlapped e.g. %s" % (tag, len(bad), bad[:4]))
            fmt = t.get("format")
            if fmt not in (None, "html", "markdown"):
                self.err("%s.format must be html|markdown" % tag)
            body = t.get("html_or_markdown")
            if body is not None and not self.is_str(body):
                self.err("%s.html_or_markdown must be a string" % tag)
            if isinstance(body, str) and body.strip():
                need = {"html": ("<table", "</table>"),
                        "markdown": ("|",)}.get(fmt or "", ())
                for tok in need:
                    if tok not in body:
                        self.err("%s.html_or_markdown does not look like %s (missing %r)"
                                 % (tag, fmt, tok))
                has_span = any((c.get("rowspan", 1) > 1 or c.get("colspan", 1) > 1)
                               for c in cells if isinstance(c, dict))
                if has_span and fmt == "markdown":
                    self.warn("%s uses markdown but has rowspan/colspan (not expressible)"
                              % tag)
                if has_span and fmt == "html" and "rowspan" not in body \
                        and "colspan" not in body:
                    self.err("%s cells have spans but the HTML has none" % tag)
            ch = t.get("header_rows")
            if ch is not None and (not isinstance(ch, int) or ch < 0 or ch > rows):
                self.err("%s.header_rows out of range" % tag)
        self.note("tables: %d" % len(tables))

    # ---------- formulas ----------
    def check_formulas(self, d, blocks):
        ids = {b.get("block_id") for b in blocks if isinstance(b, dict)}
        key, forms = self.pick(d, "formulas")
        if forms is None:
            return
        if not isinstance(forms, list):
            self.err("%s must be a list" % key)
            return
        nums = []
        for i, f in enumerate(forms):
            tag = "%s[%d]" % (key, i)
            if not isinstance(f, dict):
                self.err("%s is not an object" % tag)
                continue
            if not self.is_str(f.get("formula_id")):
                self.err("%s.formula_id missing" % tag)
            if "latex_or_plain" not in f or not self.is_str(f["latex_or_plain"]):
                self.err("%s.latex_or_plain missing" % tag)
            if "source_snippet" not in f or not self.is_str(f["source_snippet"]):
                self.warn("%s.source_snippet missing (no way to cross-check)" % tag)
            fmt = f.get("format")
            if fmt not in (None, "latex", "plain"):
                self.err("%s.format must be latex|plain" % tag)
            if fmt == "latex" and isinstance(f.get("latex_or_plain"), str):
                pass
            else:
                pass
            bid = f.get("block_id")
            if bid is not None and bid not in ids:
                self.err("%s.block_id %r not found in blocks" % (tag, bid))
            n = f.get("number")
            if n is not None:
                if not self.is_str(n):
                    self.err("%s.number must be a string or null" % tag)
                else:
                    nums.append(n.strip())
            if "confidence" in f and f["confidence"] not in CONF:
                self.err("%s.confidence must be one of %s" % (tag, sorted(CONF)))
            snip = f.get("source_snippet")
            body = f.get("latex_or_plain")
            if isinstance(snip, str) and isinstance(body, str):
                if not snip.strip() and not body.strip():
                    self.err("%s both source_snippet and latex_or_plain are empty" % tag)
        if len(set(nums)) != len(nums):
            dup = sorted({x for x in nums if nums.count(x) > 1})
            self.err("formulas[].number has duplicates: %s" % dup)
        self.note("formulas: %d" % len(forms))

    # ---------- references ----------
    def check_references(self, d, blocks):
        ids = {b.get("block_id") for b in blocks if isinstance(b, dict)}
        key, refs = self.pick(d, "references")
        if refs is None:
            return
        if not isinstance(refs, list):
            self.err("%s must be a list" % key)
            return
        seen = set()
        for i, r in enumerate(refs):
            tag = "%s[%d]" % (key, i)
            if not isinstance(r, dict):
                self.err("%s is not an object" % tag)
                continue
            rid = r.get("ref_id")
            if not self.is_str(rid) or not rid:
                self.err("%s.ref_id missing" % tag)
            elif rid in seen:
                self.err("duplicate ref_id %r" % rid)
            else:
                seen.add(rid)
            if not self.is_str(r.get("text")) or not r["text"].strip():
                self.err("%s.text missing/empty (must be verbatim)" % tag)
            bid = r.get("block_id")
            if bid is not None and bid not in ids:
                self.err("%s.block_id %r not found in blocks" % (tag, bid))
            if "page" in r and not (isinstance(r["page"], int) and r["page"] >= 1):
                self.err("%s.page must be a positive int" % tag)
        # index continuity hint
        idx = []
        for r in refs:
            if isinstance(r, dict) and isinstance(r.get("index"), str):
                m = re.match(r"^\[?\(?(\d{1,3})", r["index"].strip())
                if m:
                    idx.append(int(m.group(1)))
        if idx:
            if max(idx) != len(idx):
                self.warn("references: max index %d vs %d entries - explain in fidelity"
                          % (max(idx), len(idx)))
        self.note("references: %d" % len(refs))

    # ---------- coverage ----------
    def check_coverage(self, d, blocks, tables, formulas, refs):
        key, cov = self.pick(d, "coverage")
        if cov is None:
            self.warn("no coverage block (self-consistency cannot be checked)")
            return
        if not isinstance(cov, dict):
            self.err("%s must be an object" % key)
            return
        pairs = (("blocks_total", len(blocks)), ("tables_total", len(tables)),
                 ("formulas_total", len(formulas)),
                 ("references_total", len(refs)))
        for f, actual in pairs:
            if f in cov:
                if cov[f] != actual:
                    self.err("%s.%s=%r but actual count is %d" % (key, f, cov[f], actual))
        pt, pp = cov.get("pages_total"), cov.get("pages_parsed")
        if isinstance(pt, int) and isinstance(pp, int) and pp > pt:
            self.err("%s.pages_parsed > pages_total" % key)
        pages_from_blocks = {b.get("page") for b in blocks if isinstance(b, dict)}
        unread = cov.get("pages_unreadable") or []
        if isinstance(pt, int) and isinstance(pp, int):
            explained = len(pages_from_blocks) + len(unread)
            if pt > 0 and explained < pt:
                self.warn("%s: %d page(s) of %d neither have blocks nor are listed in "
                          "pages_unreadable" % (key, pt - explained, pt))
        cs, cb = cov.get("chars_in_source"), cov.get("chars_in_blocks")
        ratio = cov.get("ratio")
        if isinstance(cs, int) and isinstance(cb, int) and cs > 0:
            calc = round(float(cb) / float(cs), 4)
            if isinstance(ratio, (int, float)) and abs(float(ratio) - calc) > 0.02:
                self.warn("%s.ratio=%r but chars_in_blocks/chars_in_source=%.3f"
                          % (key, ratio, calc))
            if calc < 0.90:
                self.warn("%s.ratio=%.3f < 0.90 - re-check the pages for dropped lines"
                          % (key, calc))
        elif isinstance(cs, int) and cs == 0:
            self.warn("%s.chars_in_source is 0 (scanned PDF? must be in fidelity)" % key)

    # ---------- fidelity / uncertainties ----------
    def check_uncertainty(self, d):
        key, fid = self.pick(d, "fidelity")
        if fid is not None:
            if not isinstance(fid, list):
                self.err("%s must be a list" % key)
            else:
                for i, f in enumerate(fid):
                    tag = "%s[%d]" % (key, i)
                    if not isinstance(f, dict):
                        self.err("%s is not an object" % tag)
                        continue
                    if "issue" not in f or not self.is_str(f["issue"]) \
                            or len(f["issue"].strip()) < 4:
                        self.err("%s.issue missing or too short" % tag)
                    if "page" not in f and "block_ids" not in f and "location" not in f:
                        self.err("%s has no page/block_ids/location (not locatable)" % tag)
                    if "handling" not in f:
                        self.warn("%s has no handling (what was done about it?)" % tag)
                self.note("fidelity: %d" % len(fid))
        unc = d.get("uncertainties")
        if unc is not None:
            if not isinstance(unc, list):
                self.err("uncertainties must be a list")
            else:
                for i, u in enumerate(unc):
                    tag = "uncertainties[%d]" % i
                    if not isinstance(u, dict):
                        self.err("%s is not an object" % tag)
                        continue
                    if "location" not in u or not self.is_str(u["location"]):
                        self.err("%s.location missing" % tag)
                    if "issue" not in u or not self.is_str(u["issue"]):
                        self.err("%s.issue missing" % tag)
                    if "needs_human" not in u:
                        self.warn("%s.needs_human missing (default it explicitly)" % tag)
                self.note("uncertainties: %d" % len(unc))

    # ---------- running headers/footers ----------
    def check_rhf(self, d, blocks):
        rhf = d.get("running_headers_footers")
        if rhf is None:
            self.warn("no running_headers_footers list (headers must be tracked "
                      "somewhere, not mixed into blocks)")
            return
        if not isinstance(rhf, list):
            self.err("running_headers_footers must be a list")
            return
        flat = [x for x in rhf if isinstance(x, dict)]
        texts = {x.get("text", "").strip() for x in flat if x.get("text")}
        for b in blocks:
            if not isinstance(b, dict):
                continue
            t = (b.get("text") or "").strip()
            if t and t in texts:
                self.err("block %r repeats running header/footer text %r in the body"
                         % (b.get("block_id"), t))
            if re.match(r"^(Page\s+\d+(\s+of\s+\d+)?|\d{1,3}|\d+\s*/\s*\d+)$", t):
                self.err("block %r looks like a bare page number in the body" %
                         b.get("block_id"))
        for i, x in enumerate(flat):
            if x.get("position") not in ("top", "bottom"):
                self.warn("running_headers_footers[%d].position should be top|bottom" % i)

    # ---------- image-table declaration cross-check ----------
    def check_image_tables(self, d):
        """A table with no cells is only acceptable if fidelity declares why."""
        key, tables = self.pick(d, "tables")
        if not isinstance(tables, list):
            return
        image_tables = [t for t in tables
                        if isinstance(t, dict) and not t.get("cells")
                        and t.get("rows") in (0, None) and t.get("cols") in (0, None)]
        if not image_tables:
            return
        fkey, fid = self.pick(d, "fidelity")
        entries = fid if isinstance(fid, list) else []
        blob = json.dumps(entries, ensure_ascii=False)
        for t in image_tables:
            tid = t.get("table_id") or "?"
            pg = t.get("page")
            declared = (tid in blob) or (t.get("caption") and t["caption"][:20] in blob) \
                or bool(t.get("image_region") or t.get("caption_block_id"))
            if not declared:
                self.err("%s has no cells and no fidelity entry explaining the image "
                         "table" % tid)
            else:
                self.note("%s declared as image table (cells empty, fidelity present)"
                          % tid)

    # ---------- main ----------
    def run(self, d):
        self.check_top(d)
        if not isinstance(d, dict):
            return
        self.check_document(d)
        blocks = self.check_blocks(d)
        self.check_reading_order(d, blocks)
        self.check_sections(d, blocks)
        self.check_tables(d, blocks)
        self.check_formulas(d, blocks)
        refs = d.get("references") or d.get("refs") or []
        self.check_references(d, blocks)
        key, tables = self.pick(d, "tables")
        key2, forms = self.pick(d, "formulas")
        self.check_coverage(d, blocks, tables or [], forms or [],
                            refs if isinstance(refs, list) else [])
        self.check_uncertainty(d)
        self.check_image_tables(d)
        self.check_rhf(d, blocks)


def main(argv):
    strict = False
    paths = []
    for a in argv:
        if a == "--strict":
            strict = True
        elif a in ("-h", "--help"):
            sys.stderr.write(__doc__)
            return 0
        else:
            paths.append(a)
    if not paths:
        sys.stderr.write("usage: python3 src/selfcheck.py [--strict] result.json\n")
        return 2
    rc = 0
    for p in paths:
        if not os.path.isfile(p):
            sys.stderr.write("missing file: %s\n" % p)
            rc = 1
            continue
        try:
            with open(p, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception as exc:
            sys.stderr.write("invalid JSON in %s: %s\n" % (p, exc))
            rc = 1
            continue
        c = Checker()
        c.run(data)
        print("=" * 70)
        print("FILE %s" % p)
        for n in c.notes:
            print("  note  %s" % n)
        for w in c.warns:
            print("  WARN  %s" % w)
        for e in c.errors:
            print("  ERR   %s" % e)
        print("  SUMMARY errors=%d warnings=%d" % (len(c.errors), len(c.warns)))
        if c.errors or (strict and c.warns):
            print("  RESULT FAIL")
            rc = 1
        else:
            print("  RESULT PASS%s" % (" (strict)" if strict else ""))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
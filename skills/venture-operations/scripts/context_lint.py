#!/usr/bin/env python3
"""Check a seven-layer context pack before agents rely on it.

Usage:
    python context_lint.py DIR [--max-age-days 90] [--max-words 900]
                               [--max-pack-tokens 8000] [--strict]
                               [--format text|json] [--today YYYY-MM-DD]
    python context_lint.py DIR --impact "TERM" [--scope DIR ...]

DIR holds the layer files, named 01-*.md to 07-*.md. If DIR holds language
variants (01-*.en.md and 01-*.ar.md), each language is checked as its own pack.

--impact lists every place in the pack (and in any --scope folders, such as
agent role cards, workflows or an assumptions file) that mentions TERM, so a
changed decision, price or definition can be followed through. It reports and
changes nothing.

Exit status: 0 clean, 1 errors found (or warnings with --strict), 2 usage error.
Standard library only. Works with English and Arabic packs.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

RULES = {
    "CTX001": ("error", "Layer file is missing"),
    "CTX002": ("error", "Unfilled placeholder"),
    "CTX003": ("error", "Section has a heading but no content"),
    "CTX004": ("error", "No valid 'Last reviewed' date"),
    "CTX005": ("warning", "Not reviewed within the allowed age"),
    "CTX006": ("warning", "File is long enough to dilute an agent's attention"),
    "CTX007": ("error", "Governance layer has no approval matrix"),
    "CTX008": ("error", "Governance layer has no 'Never' rule"),
    "CTX009": ("error", "Same field has different values in two files"),
    "CTX010": ("warning", "Table cell is empty"),
    "CTX011": ("error", "Possible secret in a context file"),
    "CTX012": ("warning", "Unfinished marker"),
    "CTX013": ("error", "More than one file for the same layer"),
    "CTX014": ("warning", "Metadata field is missing"),
    "CTX015": ("error", "Metadata value is not valid"),
    "CTX016": ("warning", "Review date is in the future"),
    "CTX017": ("warning", "Pack is large enough to crowd an agent's context"),
    "CTX018": ("error", "Same action has different authority levels"),
    "CTX019": ("warning", "Authority level is not one of the defined levels"),
    "CTX020": ("error", "Action at Propose level has no named approver"),
}

# Metadata every layer carries in its header list. Keys are matched in either
# language; missing keys are warnings so that packs written before 1.1 still pass.
META = {
    "version": ("version", "الإصدار"),
    "review_every": ("review every", "دورية المراجعة"),
    "confidentiality": ("confidentiality", "التصنيف"),
    "applies_to": ("applies to", "ينطبق على"),
}
OPTIONAL_META = {"source of truth", "مصدر الحقيقة"}
CONFIDENTIALITY = {"public", "internal", "confidential", "restricted",
                   "عام", "داخلي", "سري", "مقيد"}
TASHKEEL_RE = re.compile(r"[\u064B-\u0652\u0640]")
LEVELS = {
    "act": "act", "act with review": "act-review", "propose": "propose",
    "propose with two approvers": "propose-2", "never": "never",
    "نفذ": "act", "نفذ مع مراجعة": "act-review", "اقترح": "propose",
    "اقترح بموافقتين": "propose-2", "ممنوع": "never",
}
ACTION_HEADS = {"action", "الإجراء", "الاجراء"}
LEVEL_HEADS = {"level", "المستوى"}
APPROVER_HEADS = {"approver", "المعتمد"}
NO_ONE = {"", "none", "no one", "-", "—", "n/a", "لا يوجد", "لا أحد", "لا احد"}

LAYER_RE = re.compile(r"^(0[1-7])-.+?(?:\.(en|ar))?\.md$")
PLACEHOLDER_RE = re.compile(r"\{\{.*?\}\}")
REVIEWED_RE = re.compile(
    r"\*\*(?:Last reviewed|Reviewed|Updated|آخر مراجعة|تاريخ المراجعة|آخر تحديث):\*\*\s*(\S+)"
)
FIELD_RE = re.compile(r"^\s*-\s*\*\*(.+?):\*\*\s*(.+?)\s*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
NEVER_RE = re.compile(r"\bnever\b|ممنوع|يُمنع|يمنع", re.IGNORECASE)
MARKER_RE = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b|لاحقًا يُحدد|يحدد لاحقا")
SECRET_RES = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)\b(password|passwd|api[_-]?key|secret|token)\s*[:=]\s*['\"]?[^\s'\"`{<]{8,}"),
]
# Fields that every layer repeats and that are expected to differ.
PER_FILE_FIELDS = {
    "owner", "last reviewed", "reviewed", "updated",
    "المسؤول", "آخر مراجعة", "تاريخ المراجعة", "آخر تحديث",
} | {k for pair in META.values() for k in pair} | OPTIONAL_META


def norm(text: str) -> str:
    """Casefold, drop Arabic diacritics and Markdown emphasis, collapse spaces."""
    text = TASHKEEL_RE.sub("", text.replace("**", "").replace("`", ""))
    return re.sub(r"\s+", " ", text).strip().casefold()


def estimate_tokens(text: str) -> int:
    """Rough token estimate. Arabic script tokenises more densely than English."""
    arabic = len(re.findall(r"[\u0600-\u06FF]", text))
    other = len(text) - arabic
    return int(arabic / 2.5 + other / 4)


def strip_code(lines):
    """Yield (number, line) outside fenced code blocks."""
    fenced = False
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            yield i, line


def is_table_row(line: str) -> bool:
    s = line.strip()
    return s.startswith("|") and s.endswith("|") and len(s) > 2


def is_separator(line: str) -> bool:
    return bool(re.fullmatch(r"\|?[\s:|-]+\|?", line.strip())) and "-" in line


def split_cells(line: str):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def lint_file(path: Path, layer: str, args, today, findings, fields, authority):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    add = lambda rule, ln, detail: findings.append(
        {"file": str(path), "line": ln, "rule": rule,
         "severity": RULES[rule][0], "message": RULES[rule][1], "detail": detail})

    body = list(strip_code(lines))

    for ln, line in body:
        for m in PLACEHOLDER_RE.finditer(line):
            add("CTX002", ln, m.group(0)[:60])
        m = MARKER_RE.search(line)
        if m:
            add("CTX012", ln, m.group(0))
        for rx in SECRET_RES:
            if rx.search(line):
                add("CTX011", ln, "value hidden")
                break

    # Empty sections: a heading followed by a heading of the same or higher
    # level (or end of file) with nothing in between.
    headings = [(ln, len(m.group(1)), m.group(2))
                for ln, line in body if (m := HEADING_RE.match(line))]
    content_lines = {ln for ln, line in body if line.strip() and not HEADING_RE.match(line)}
    for idx, (ln, level, title) in enumerate(headings):
        if level < 2:
            continue
        end = len(lines) + 1
        for nln, nlevel, _ in headings[idx + 1:]:
            if nlevel <= level:
                end = nln
                break
        if not any(ln < c < end for c in content_lines):
            add("CTX003", ln, title)

    # Metadata
    meta = {}
    for ln, line in body:
        fm = FIELD_RE.match(line)
        if fm:
            key = norm(fm.group(1))
            for name, keys in META.items():
                if key in keys and name not in meta:
                    meta[name] = (fm.group(2).strip(), ln)
    for name in META:
        if name not in meta:
            add("CTX014", 1, f"add - **{META[name][0].capitalize()}:** (or {META[name][1]})")
    review_days = None
    if "review_every" in meta and not PLACEHOLDER_RE.search(meta["review_every"][0]):
        digits = re.search(r"\d+", meta["review_every"][0].translate(
            str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
        if digits and int(digits.group(0)) > 0:
            review_days = int(digits.group(0))
        else:
            add("CTX015", meta["review_every"][1], "review every: give a number of days, e.g. 90")
    if "confidentiality" in meta and not PLACEHOLDER_RE.search(meta["confidentiality"][0]):
        if norm(meta["confidentiality"][0]) not in CONFIDENTIALITY:
            add("CTX015", meta["confidentiality"][1],
                "confidentiality: public, internal, confidential or restricted "
                "(عام، داخلي، سري، مقيد)")

    # Review date
    m = REVIEWED_RE.search(text)
    reviewed = None
    if m:
        try:
            reviewed = dt.date.fromisoformat(m.group(1).rstrip(".,،"))
        except ValueError:
            reviewed = None
    if reviewed is None:
        if not (m and PLACEHOLDER_RE.search(m.group(1))):
            add("CTX004", 1, "expected - **Last reviewed:** YYYY-MM-DD")
    else:
        age = (today - reviewed).days
        # The file's own cycle rules; an explicit --max-age-days tightens it.
        candidates = [d for d in (review_days, args.max_age_days) if d]
        limit = min(candidates) if candidates else 90
        if age < 0:
            add("CTX016", 1, f"{reviewed.isoformat()} is after {today.isoformat()}")
        elif age > limit:
            source = ("this file's review cycle" if limit == review_days
                      else "--max-age-days" if args.max_age_days else "default")
            add("CTX005", 1, f"{age} days old; limit is {limit} ({source})")

    words = len(re.findall(r"\S+", text))
    if words > args.max_words:
        add("CTX006", 1, f"{words} words; limit is {args.max_words}")

    # Tables
    data_rows = 0
    for ln, line in body:
        if is_table_row(line) and not is_separator(line):
            cells = split_cells(line)
            data_rows += 1
            # Skip the blank corner cell of a header row and continuation rows
            # where the first cell is intentionally blank.
            if any(c == "" for c in cells[1:]):
                add("CTX010", ln, line.strip()[:60])

    # Authority tables: any table with an action column and a level column.
    head = None
    for ln, line in body:
        if not is_table_row(line):
            head = None
            continue
        if is_separator(line):
            continue
        cells = split_cells(line)
        if head is None:
            names = [norm(c) for c in cells]
            find = lambda options: next((i for i, n in enumerate(names) if n in options), None)
            ia, il, ip = find(ACTION_HEADS), find(LEVEL_HEADS), find(APPROVER_HEADS)
            head = (ia, il, ip) if ia is not None and il is not None else (None, None, None)
            continue
        ia, il, ip = head
        if ia is None or max(ia, il) >= len(cells):
            continue
        action, level = cells[ia], cells[il]
        if PLACEHOLDER_RE.search(action) or PLACEHOLDER_RE.search(level):
            continue
        canon = LEVELS.get(norm(level))
        if canon is None:
            add("CTX019", ln, f"'{level}' for '{action[:40]}'")
            continue
        authority.append((norm(action), action, canon, str(path), ln))
        if canon in ("propose", "propose-2") and ip is not None and ip < len(cells):
            approver = cells[ip]
            if not PLACEHOLDER_RE.search(approver) and norm(approver) in NO_ONE:
                add("CTX020", ln, action[:60])

    if layer == "06":
        table_blocks, current = [], 0
        for _, line in body:
            if is_table_row(line):
                if not is_separator(line):
                    current += 1
            else:
                if current:
                    table_blocks.append(current)
                current = 0
        if current:
            table_blocks.append(current)
        # header row + at least two rules
        if not any(n >= 3 for n in table_blocks):
            add("CTX007", 1, "add a table of actions with a level for each")
        if not NEVER_RE.search(text):
            add("CTX008", 1, "state at least one action agents must never take")

    for ln, line in body:
        m = FIELD_RE.match(line)
        if not m:
            continue
        key = re.sub(r"\s+", " ", m.group(1).strip().lower())
        val = re.sub(r"\s+", " ", m.group(2).strip())
        if key in PER_FILE_FIELDS or PLACEHOLDER_RE.search(val):
            continue
        fields.setdefault(key, []).append((val, str(path), ln))


def lint_pack(files: dict, label: str, args, today):
    findings = []
    fields: dict = {}
    authority: list = []
    for layer in ("01", "02", "03", "04", "05", "06", "07"):
        paths = files.get(layer, [])
        if not paths:
            findings.append({"file": label, "line": 0, "rule": "CTX001",
                             "severity": "error", "message": RULES["CTX001"][1],
                             "detail": f"layer {layer}"})
            continue
        if len(paths) > 1:
            findings.append({"file": str(paths[1]), "line": 0, "rule": "CTX013",
                             "severity": "error", "message": RULES["CTX013"][1],
                             "detail": f"layer {layer}: " + ", ".join(p.name for p in paths)})
        for p in paths:
            lint_file(p, layer, args, today, findings, fields, authority)

    for key, entries in fields.items():
        values = {}
        for val, f, ln in entries:
            values.setdefault(val.casefold(), (val, f, ln))
        files_involved = {f for _, f, _ in entries}
        if len(values) > 1 and len(files_involved) > 1:
            shown = "; ".join(f"{Path(f).name}:{ln} = {v[:40]}" for v, f, ln in values.values())
            _, f, ln = entries[-1]
            findings.append({"file": f, "line": ln, "rule": "CTX009",
                             "severity": "error", "message": RULES["CTX009"][1],
                             "detail": f"'{key}': {shown}"})

    by_action: dict = {}
    for key, action, level, f, ln in authority:
        by_action.setdefault(key, []).append((action, level, f, ln))
    for key, rows in by_action.items():
        if len({lv for _, lv, _, _ in rows}) > 1:
            shown = "; ".join(f"{Path(f).name}:{ln} = {lv}" for _, lv, f, ln in rows)
            _, _, f, ln = rows[-1]
            findings.append({"file": f, "line": ln, "rule": "CTX018", "severity": "error",
                             "message": RULES["CTX018"][1],
                             "detail": f"'{rows[0][0][:40]}': {shown}"})

    total = sum(estimate_tokens(p.read_text(encoding="utf-8"))
                for paths in files.values() for p in paths)
    if total > args.max_pack_tokens:
        findings.append({"file": label, "line": 0, "rule": "CTX017", "severity": "warning",
                         "message": RULES["CTX017"][1],
                         "detail": f"about {total} tokens; limit is {args.max_pack_tokens}"})
    return findings


IMPACT_KINDS = [
    ("context layer", re.compile(r"(^|/)0[1-7]-[^/]*\.md$")),
    ("agent role card", re.compile(r"role-card|role_card|بطاقة")),
    ("approval matrix", re.compile(r"approval-matrix")),
    ("workflow", re.compile(r"(^|/)workflows?/")),
    ("financial assumptions", re.compile(r"assumptions[^/]*\.json$")),
    ("evaluation", re.compile(r"(^|/)evaluations?/|\.jsonl$")),
    ("decision record", re.compile(r"decision")),
    ("template", re.compile(r"(^|/)(templates|assets)/")),
]


def impact(root: Path, term: str, scopes: list, as_json: bool) -> int:
    """List every mention of TERM so the owner can update what depends on it."""
    needle = norm(term)
    if not needle:
        print("--impact needs a non-empty term", file=sys.stderr)
        return 2
    files = []
    for base in [root, *scopes]:
        if base.is_file():
            files.append(base)
        elif base.is_dir():
            files += [p for p in sorted(base.rglob("*"))
                      if p.is_file() and p.suffix in {".md", ".json", ".jsonl", ".csv", ".txt"}]
        else:
            print(f"not found: {base}", file=sys.stderr)
            return 2
    hits = []
    for f in dict.fromkeys(files):
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        rel = f.as_posix()
        kind = next((k for k, rx in IMPACT_KINDS if rx.search(rel)), "other")
        for i, line in enumerate(lines, 1):
            if needle in norm(line):
                hits.append({"kind": kind, "file": str(f), "line": i, "text": line.strip()[:120]})
    if as_json:
        print(json.dumps({"term": term, "mentions": hits}, ensure_ascii=False, indent=2))
    else:
        kinds: dict = {}
        for h in hits:
            kinds.setdefault(h["kind"], []).append(h)
        for kind, items in kinds.items():
            print(f"## {kind} ({len(items)})")
            for h in items:
                print(f"  {h['file']}:{h['line']}  {h['text']}")
        files_hit = len({h['file'] for h in hits})
        print(f"\n{len(hits)} mention(s) of '{term}' in {files_hit} file(s). "
              "Review each before the change takes effect.")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("directory")
    ap.add_argument("--max-age-days", type=int, default=None,
                    help="maximum age of a review; defaults to each file's 'Review every', else 90")
    ap.add_argument("--max-words", type=int, default=900)
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD), for tests")
    ap.add_argument("--max-pack-tokens", type=int, default=8000,
                    help="warn when the whole pack is estimated above this many tokens")
    ap.add_argument("--impact", metavar="TERM",
                    help="list every mention of TERM instead of linting")
    ap.add_argument("--scope", nargs="*", default=[], metavar="PATH",
                    help="extra folders or files to search with --impact")
    args = ap.parse_args(argv)

    root = Path(args.directory)
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2
    if args.impact is not None:
        return impact(root, args.impact, [Path(x) for x in args.scope], args.format == "json")
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()

    packs: dict = {}
    for p in sorted(root.iterdir()):
        m = LAYER_RE.match(p.name)
        if m and p.is_file():
            packs.setdefault(m.group(2) or "", {}).setdefault(m.group(1), []).append(p)
    if not packs:
        packs[""] = {}

    findings = []
    for lang, files in sorted(packs.items()):
        label = f"{root}" + (f" [{lang}]" if lang else "")
        findings += lint_pack(files, label, args, today)

    errors = sum(f["severity"] == "error" for f in findings)
    warnings = len(findings) - errors

    if args.format == "json":
        print(json.dumps({"errors": errors, "warnings": warnings, "findings": findings},
                         ensure_ascii=False, indent=2))
    else:
        for f in findings:
            loc = f["file"] + (f":{f['line']}" if f["line"] else "")
            print(f"{loc}: {f['severity']} {f['rule']} {f['message']}: {f['detail']}")
        print(f"\n{errors} error(s), {warnings} warning(s) in {root}")
        if not findings:
            print("Context pack is complete and consistent.")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())

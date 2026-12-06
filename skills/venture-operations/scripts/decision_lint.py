#!/usr/bin/env python3
"""Check decision records and build the decision register.

Usage:
    python decision_lint.py DIR [--register OUT.md] [--lang en|ar]
                                [--today YYYY-MM-DD] [--strict] [--format text|json]

DIR holds decision records written from the decision-record template, one
Markdown file each, in English or Arabic. Every record is checked for the
fields a traceable decision needs, and the register lists them all by review
date so that no decision is forgotten.

Two rules carry most of the weight:
  Confidence is not evidence: a record whose confidence runs two or more points
    ahead of its evidence score is flagged.
  A person is accountable: an agent may prepare a decision, never own it.

Exit status: 0 clean, 1 errors (or warnings with --strict), 2 usage error.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

RULES = {
    "DEC001": ("error", "Required field is missing or empty"),
    "DEC002": ("error", "Unfilled placeholder"),
    "DEC003": ("error", "Required section is empty"),
    "DEC004": ("warning", "Confidence runs ahead of evidence"),
    "DEC005": ("warning", "Review date has passed"),
    "DEC006": ("error", "Hard-to-reverse decision lacks alternatives or an approver"),
    "DEC007": ("error", "Accountable owner is not a person"),
    "DEC008": ("error", "Field value is not valid"),
    "DEC009": ("warning", "Assumption has no test"),
    "DEC010": ("error", "Two records share the same id"),
}

FIELDS = {  # canonical: (English label, Arabic label)
    "id": ("id", "المعرف"),
    "decision": ("decision", "القرار"),
    "status": ("status", "الحالة"),
    "accountable": ("accountable", "المسؤول المساءل"),
    "approval": ("approval authority", "جهة الاعتماد"),
    "decided_on": ("decided on", "تاريخ القرار"),
    "review_on": ("review on", "موعد المراجعة"),
    "reversibility": ("reversibility", "قابلية التراجع"),
    "confidence": ("confidence", "درجة الثقة"),
    "evidence": ("evidence score", "درجة الدليل"),
    "layers": ("context layers affected", "طبقات السياق المتأثرة"),
}
REQUIRED = ["id", "decision", "status", "accountable", "approval", "review_on",
            "reversibility", "confidence", "evidence"]
SECTIONS = {  # canonical: (English heading, Arabic heading)
    "evidence": ("evidence", "الأدلة"),
    "assumptions": ("unverified assumptions", "افتراضات لم يتحقق منها"),
    "alternatives": ("alternatives considered", "البدائل المدروسة"),
    "wrong": ("if we are wrong", "إن كنا مخطئين"),
    "reassess": ("reassess when", "إعادة التقييم عند"),
}
STATUS = {"proposed": "proposed", "decided": "decided", "superseded": "superseded",
          "reversed": "reversed", "مقترح": "proposed", "معتمد": "decided",
          "مستبدل": "superseded", "متراجع عنه": "reversed"}
REVERSIBILITY = {"reversible": "reversible", "costly to reverse": "costly",
                 "irreversible": "irreversible", "قابل للتراجع": "reversible",
                 "مكلف التراجع": "costly", "غير قابل للتراجع": "irreversible"}
NOT_A_PERSON = re.compile(r"\bagent\b|\bbot\b|وكيل|روبوت", re.IGNORECASE)
NO_ONE = {"", "none", "-", "—", "n/a", "لا يوجد", "لا أحد"}
PLACEHOLDER = re.compile(r"\{\{.*?\}\}")
FIELD_RE = re.compile(r"^\s*-\s*\*\*(.+?):\*\*\s*(.*?)\s*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
TASHKEEL = re.compile(r"[ً-ْـ]")


def norm(s: str) -> str:
    s = TASHKEEL.sub("", s.replace("**", "")).replace("أ", "ا").replace("إ", "ا")
    return re.sub(r"\s+", " ", s).strip().casefold()


def score(value: str):
    m = re.fullmatch(r"\s*([1-5])\s*(?:/\s*5)?\s*", value.translate(str.maketrans("٠١٢٣٤٥", "012345")))
    return int(m.group(1)) if m else None


def date(value: str):
    try:
        return dt.date.fromisoformat(value.strip())
    except ValueError:
        return None


def parse(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    fields, sections, current = {}, {}, None
    labels = {norm(lbl): key for key, pair in FIELDS.items() for lbl in pair}
    heads = {norm(h): key for key, pair in SECTIONS.items() for h in pair}
    for i, line in enumerate(lines, 1):
        h = HEADING_RE.match(line)
        if h:
            current = heads.get(norm(h.group(2))) if len(h.group(1)) == 2 else None
            if current:
                sections[current] = {"line": i, "rows": [], "text": []}
            continue
        f = FIELD_RE.match(line)
        if f and current is None and norm(f.group(1)) in labels:
            fields.setdefault(labels[norm(f.group(1))], (f.group(2), i))
            continue
        if current and line.strip():
            s = line.strip()
            if s.startswith("|"):
                if re.fullmatch(r"\|?[\s:|-]+\|?", s):
                    continue
                sections[current]["rows"].append(([c.strip() for c in s.strip("|").split("|")], i))
            else:
                sections[current]["text"].append(s)
    return {"fields": fields, "sections": sections, "lines": lines}


def lint(path: Path, rec: dict, today: dt.date) -> list:
    out = []
    add = lambda rule, ln, detail: out.append({
        "file": str(path), "line": ln, "rule": rule, "severity": RULES[rule][0],
        "message": RULES[rule][1], "detail": detail})
    f = rec["fields"]
    for i, line in enumerate(rec["lines"], 1):
        for m in PLACEHOLDER.finditer(line):
            add("DEC002", i, m.group(0)[:60])
    get = lambda k: f.get(k, ("", 0))
    for k in REQUIRED:
        v, ln = get(k)
        if not v.strip() and not PLACEHOLDER.search(v):
            add("DEC001", ln, FIELDS[k][0])
    if any(m["rule"] == "DEC002" for m in out):
        return out  # a template in progress; value checks would only repeat it

    status = STATUS.get(norm(get("status")[0]))
    if get("status")[0] and status is None:
        add("DEC008", get("status")[1], "status: proposed, decided, superseded or reversed")
    rev = REVERSIBILITY.get(norm(get("reversibility")[0]))
    if get("reversibility")[0] and rev is None:
        add("DEC008", get("reversibility")[1], "reversibility: reversible, costly to reverse or irreversible")
    conf, evid = score(get("confidence")[0]), score(get("evidence")[0])
    for k, v in (("confidence", conf), ("evidence", evid)):
        if get(k)[0] and v is None:
            add("DEC008", get(k)[1], f"{FIELDS[k][0]}: a whole number from 1 to 5")
    if status == "decided" and not date(get("decided_on")[0]):
        add("DEC001" if not get("decided_on")[0] else "DEC008", get("decided_on")[1],
            "decided on: YYYY-MM-DD for a decided record")
    review = date(get("review_on")[0])
    if get("review_on")[0] and review is None:
        add("DEC008", get("review_on")[1], "review on: YYYY-MM-DD")

    if conf is not None and evid is not None and conf - evid >= 2:
        add("DEC004", get("confidence")[1],
            f"confidence {conf} against evidence {evid}; gather evidence or lower confidence")
    if review and status in ("decided", "proposed") and review < today:
        add("DEC005", get("review_on")[1], f"{review.isoformat()} is before {today.isoformat()}")
    acc = get("accountable")[0]
    if acc and NOT_A_PERSON.search(acc):
        add("DEC007", get("accountable")[1], "name the person who answers for it; agents prepare, people decide")

    s = rec["sections"]
    for key in SECTIONS:
        sec = s.get(key)
        if sec is None or not (sec["rows"][1:] or sec["text"]):
            add("DEC003", sec["line"] if sec else 0, SECTIONS[key][0])
    alts = len(s.get("alternatives", {}).get("rows", [])[1:])
    approver = norm(get("approval")[0])
    no_one = {norm(x) for x in NO_ONE}
    if rev in ("costly", "irreversible") and (alts < 2 or approver in no_one):
        add("DEC006", get("reversibility")[1],
            f"{alts} alternative(s), approver '{get('approval')[0] or 'none'}'; need at least two and a named approver")
    for cells, ln in s.get("assumptions", {}).get("rows", [])[1:]:
        if len(cells) < 3 or not cells[2].strip():
            add("DEC009", ln, cells[0][:60] if cells else "")
    return out


def write_register(path: Path, records: list, lang: str, findings: list):
    ar = lang == "ar"
    head = (["المعرّف", "القرار", "الحالة", "المسؤول المساءَل", "قابلية التراجع", "الثقة / الدليل",
             "موعد المراجعة", "تنبيهات"] if ar else
            ["Id", "Decision", "Status", "Accountable", "Reversibility", "Confidence / evidence",
             "Review on", "Flags"])
    title = "سجل القرارات" if ar else "Decision register"
    note = ("مرتّب حسب موعد المراجعة. أُنشئ بأداة decision_lint.py من سجلات القرارات؛ لا يُحرَّر يدويًا."
            if ar else
            "Sorted by review date. Built by decision_lint.py from the decision records; do not edit by hand.")
    flags: dict = {}
    for x in findings:
        flags.setdefault(x["file"], set()).add(x["rule"])
    rows = []
    for p, rec in records:
        g = lambda k: rec["fields"].get(k, ("", 0))[0].replace("|", "/")
        rows.append((g("review_on") or "9999", [
            g("id"), g("decision"), g("status"), g("accountable"), g("reversibility"),
            f"{g('confidence')} / {g('evidence')}", g("review_on"),
            " ".join(sorted(flags.get(str(p), []))) or "—"]))
    out = [f"# {title}", "", note, "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(cells) + " |" for _, cells in sorted(rows, key=lambda r: r[0])]
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("directory")
    ap.add_argument("--register", help="write the decision register to this Markdown file")
    ap.add_argument("--lang", choices=["en", "ar"], default="en", help="language of the register")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD)")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    args = ap.parse_args(argv)

    root = Path(args.directory)
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    register = Path(args.register).resolve() if args.register else None
    files = [p for p in sorted(root.glob("*.md"))
             if p.name.lower() != "readme.md" and p.resolve() != register]
    records, findings, ids = [], [], {}
    for p in files:
        rec = parse(p)
        if "id" not in rec["fields"] and "decision" not in rec["fields"]:
            continue  # not a decision record
        records.append((p, rec))
        findings += lint(p, rec, today)
        rid = rec["fields"].get("id", ("", 0))[0]
        if rid and not PLACEHOLDER.search(rid):
            if rid in ids:
                findings.append({"file": str(p), "line": rec["fields"]["id"][1], "rule": "DEC010",
                                 "severity": "error", "message": RULES["DEC010"][1],
                                 "detail": f"{rid} also in {ids[rid].name}"})
            ids[rid] = p
    if args.register:
        register.parent.mkdir(parents=True, exist_ok=True)
        write_register(register, records, args.lang, findings)

    errors = sum(x["severity"] == "error" for x in findings)
    warnings = len(findings) - errors
    if args.format == "json":
        print(json.dumps({"records": len(records), "errors": errors, "warnings": warnings,
                          "findings": findings}, ensure_ascii=False, indent=2))
    else:
        for x in findings:
            loc = x["file"] + (f":{x['line']}" if x["line"] else "")
            print(f"{loc}: {x['severity']} {x['rule']} {x['message']}: {x['detail']}")
        print(f"\n{len(records)} record(s), {errors} error(s), {warnings} warning(s) in {root}")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())

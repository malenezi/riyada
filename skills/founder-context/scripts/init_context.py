#!/usr/bin/env python3
"""Start a seven-layer context pack from ten facts about the company.

Usage:
    python init_context.py --lang en|ar --dir ./context            # asks questions
    python init_context.py --lang ar --dir ./context --answers a.json
    python init_context.py --print-questions --lang ar             # show the questions

Writes 01-business-identity.md to 07-memory-learning.md into --dir and a
CLAUDE.md beside it (or where --claude points). Every fact not collected stays
as a {{placeholder}}, so the context linter lists exactly what is still missing.
Nothing is invented: an unanswered question leaves its placeholder in place.

Exit status: 0 written, 1 refused (files exist; use --force), 2 usage error.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAYERS = ["01-business-identity", "02-strategy", "03-customer-market", "04-operations",
          "05-knowledge-data", "06-authority-governance", "07-memory-learning"]

# key: (English question, Arabic question, example)
QUESTIONS = [
    ("owner", "Who keeps these files current (name and role)?",
     "من المسؤول عن تحديث هذه الملفات (الاسم والدور)؟", "Noura (co-founder, product)"),
    ("company", "Company trading name?", "الاسم التجاري للمنشأة؟", "Mawja"),
    ("what_we_do", "In one sentence: who you serve, what problem you remove, and how.",
     "في جملة واحدة: من تخدمون، وأي مشكلة تزيلون، وكيف؟",
     "Daily reorder lists for independent cafés"),
    ("based_in", "City and country?", "المدينة والدولة؟", "Riyadh, Saudi Arabia"),
    ("stage", "Stage (idea, pre-seed, seed, growth)?",
     "المرحلة (فكرة، ما قبل البذرة، البذرة، النمو)؟", "pre-seed"),
    ("who_pays", "Who pays you?", "من يدفع لكم؟", "Café owner"),
    ("pricing", "Plans and prices, with currency?", "الباقات والأسعار مع العملة؟",
     "SAR 450 per branch per month"),
    ("segment", "Ideal customer segment (industry, size, geography)?",
     "شريحة العميل المثالي (القطاع، الحجم، النطاق الجغرافي)؟",
     "Independent cafés with 1 to 5 branches in Riyadh"),
    ("objective", "The most important objective this quarter, with a number and a date?",
     "أهم هدف هذا الربع، برقم وتاريخ؟", "Paying branches from 6 to 30 by 2027-01-31"),
    ("never", "One action agents must never take?",
     "إجراء واحد يُمنع على الوكلاء تنفيذه مطلقًا؟",
     "place an order with a supplier on a customer's behalf"),
]

# Field labels per language, used to locate "- **Label:** {{...}}" lines.
FIELDS = {
    "en": {"company": "Name", "based_in": "Based in", "stage": "Stage",
           "who_pays": "Who pays", "pricing": "Pricing", "segment": "Segment"},
    "ar": {"company": "الاسم", "based_in": "المقر", "stage": "المرحلة",
           "who_pays": "من يدفع", "pricing": "التسعير", "segment": "الشريحة"},
}
HEADER = {
    "en": {"owner": "Owner", "reviewed": "Last reviewed", "version": "Version",
           "every": "Review every", "conf": "Confidentiality", "applies": "Applies to"},
    "ar": {"owner": "المسؤول", "reviewed": "آخر مراجعة", "version": "الإصدار",
           "every": "دورية المراجعة", "conf": "التصنيف", "applies": "ينطبق على"},
}
# Review cycle in days and confidentiality per layer: defaults the owner can change.
DEFAULTS = {"01": (180, "internal"), "02": (30, "internal"), "03": (90, "internal"),
            "04": (90, "internal"), "05": (30, "confidential"),
            "06": (30, "confidential"), "07": (30, "internal")}
WORDS = {
    "en": {"internal": "internal", "confidential": "confidential", "all": "All agents",
           "every": "{n} days", "created": "Created with init_context.py",
           "never": "Never {x}", "stage": {}},
    "ar": {"internal": "داخلي", "confidential": "سري", "all": "جميع الوكلاء",
           "every": "كل {n} يومًا", "created": "أُنشئ بأداة init_context.py",
           "never": "يُمنع {x}", "stage": {}},
}


def find_templates(explicit: str | None) -> Path:
    candidates = [Path(explicit)] if explicit else [HERE.parent / "assets", HERE.parent.parent / "context"]
    for c in candidates:
        if (c / f"{LAYERS[0]}.en.md").exists():
            return c
    print("error: layer templates not found; pass --templates DIR", file=sys.stderr)
    sys.exit(2)


def set_field(text: str, label: str, value: str) -> str:
    """Replace the placeholder value of '- **label:** {{...}}' with value."""
    rx = re.compile(r"^(\s*-\s*\*\*" + re.escape(label) + r":\*\*\s*)(.*)$", re.M)
    return rx.sub(lambda m: m.group(1) + value if "{{" in m.group(2) else m.group(0), text, count=1)


def fill_layer(text: str, layer: str, lang: str, a: dict, today: str) -> str:
    h, w = HEADER[lang], WORDS[lang]
    days, conf = DEFAULTS[layer[:2]]
    if a.get("owner"):
        text = set_field(text, h["owner"], a["owner"])
    text = set_field(text, h["reviewed"], today)
    text = set_field(text, h["version"], "1.0")
    text = re.sub(r"(\*\*" + re.escape(h["every"]) + r":\*\*\s*).*$",
                  lambda m: m.group(1) + w["every"].format(n=days), text, count=1, flags=re.M)
    text = set_field(text, h["conf"], w[conf])
    text = set_field(text, h["applies"], w["all"])
    for key, label in FIELDS[lang].items():
        if a.get(key):
            text = set_field(text, label, a[key])
    if layer.startswith("01") and a.get("what_we_do"):
        text = re.sub(r"^\{\{(One sentence|جملة)[^\n]*\}\}$", a["what_we_do"], text, count=1, flags=re.M)
    if layer.startswith("02") and a.get("objective"):
        text = re.sub(r"^1\. \{\{.*$", "1. " + a["objective"], text, count=1, flags=re.M)
    if layer.startswith("06") and a.get("never"):
        text = re.sub(r"^- (Never|يُمنع) \{\{.*$", "- " + w["never"].format(x=a["never"]),
                      text, count=1, flags=re.M)
    # First change-history row.
    owner = a.get("owner") or "{{name}}"
    text = re.sub(r"^\| \{\{YYYY-MM-DD\}\} \| \{\{1\.0\}\} \|.*\|$",
                  f"| {today} | 1.0 | {w['created']} | {owner} |", text, count=1, flags=re.M)
    return text


def fill_claude(text: str, a: dict, ctx_rel: str) -> str:
    if a.get("company"):
        text = re.sub(r"\{\{(Company name|اسم المنشأة)\}\}", a["company"], text)
    if a.get("objective"):
        text = re.sub(r"^\{\{(The one or two|أمر أو أمران)[^\n]*\}\}$", a["objective"], text,
                      count=1, flags=re.M)
    text = text.replace("`context/", f"`{ctx_rel}/") if ctx_rel != "context" else text
    return text


def ask(lang: str) -> dict:
    out = {}
    intro = ("Ten questions. Press Enter to skip one; it stays a {{placeholder}}."
             if lang == "en" else "عشرة أسئلة. اضغط Enter لتجاوز أي سؤال؛ يبقى حقلًا للتعبئة.")
    print(intro)
    for i, (key, en, ar, example) in enumerate(QUESTIONS, 1):
        q = en if lang == "en" else ar
        try:
            value = input(f"{i}. {q}\n   ({example})\n> ").strip()
        except EOFError:
            value = ""
        if value:
            out[key] = value
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--lang", choices=["en", "ar"], default="en")
    ap.add_argument("--dir", default="context", help="folder for the seven layer files")
    ap.add_argument("--claude", help="where to write CLAUDE.md (default: beside --dir)")
    ap.add_argument("--answers", help="JSON file with answers, for non-interactive use")
    ap.add_argument("--templates", help="folder holding the layer templates")
    ap.add_argument("--today", help="date to stamp (YYYY-MM-DD); defaults to today")
    ap.add_argument("--force", action="store_true", help="overwrite existing files")
    ap.add_argument("--print-questions", action="store_true")
    args = ap.parse_args(argv)

    if args.print_questions:
        for i, (key, en, ar, example) in enumerate(QUESTIONS, 1):
            print(f"{i}. [{key}] {en if args.lang == 'en' else ar}  e.g. {example}")
        return 0

    today = args.today or dt.date.today().isoformat()
    try:
        dt.date.fromisoformat(today)
    except ValueError:
        print("error: --today must be YYYY-MM-DD", file=sys.stderr)
        return 2
    if args.answers:
        try:
            answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            print(f"error: cannot read {args.answers}: {e}", file=sys.stderr)
            return 2
        unknown = set(answers) - {q[0] for q in QUESTIONS}
        if unknown:
            print("error: unknown answer keys: " + ", ".join(sorted(unknown)), file=sys.stderr)
            return 2
        answers = {k: str(v).strip() for k, v in answers.items() if str(v).strip()}
    else:
        answers = ask(args.lang)

    templates = find_templates(args.templates)
    out = Path(args.dir)
    claude = Path(args.claude) if args.claude else out.parent / "CLAUDE.md"
    targets = [out / f"{name}.md" for name in LAYERS] + [claude]
    existing = [t for t in targets if t.exists()]
    if existing and not args.force:
        print("refused: these files exist (use --force to overwrite): "
              + ", ".join(str(t) for t in existing), file=sys.stderr)
        return 1

    out.mkdir(parents=True, exist_ok=True)
    claude.parent.mkdir(parents=True, exist_ok=True)
    left = 0
    for name in LAYERS:
        src = templates / f"{name}.{args.lang}.md"
        text = fill_layer(src.read_text(encoding="utf-8"), name, args.lang, answers, today)
        left += len(re.findall(r"\{\{.*?\}\}", text))
        (out / f"{name}.md").write_text(text, encoding="utf-8")
    try:
        ctx_rel = out.resolve().relative_to(claude.parent.resolve()).as_posix()
    except ValueError:
        ctx_rel = str(out)
    ctext = fill_claude((templates / f"CLAUDE.template.{args.lang}.md").read_text(encoding="utf-8"),
                        answers, ctx_rel)
    claude.write_text(ctext, encoding="utf-8")

    print(f"wrote {len(LAYERS)} layer files to {out} and {claude}")
    print(f"answered {len(answers)} of {len(QUESTIONS)} questions; {left} placeholders remain.")
    print(f"next: python context_lint.py {out}   (lists every gap to close)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

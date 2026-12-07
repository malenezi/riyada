#!/usr/bin/env python3
"""Recommend the Riyada skill and workflow for a founder's objective.

    python tools/route.py "I need to raise a seed round in six months"
    python tools/route.py "أريد أن أعرف هل وكيل الدعم جاهز للإطلاق" --context ./context
    python tools/route.py "..." --format json --top 3

Reads registry.json and answers seven questions: which venture stage this is,
what outcome is wanted, which skill fits, what context and evidence are
missing, which templates to prepare, which decisions only the founder can
make, and which workflow comes next.

Matching is deterministic keyword scoring in English and Arabic, so the same
objective always gives the same answer. The router recommends and prepares; it
approves nothing and makes no business decision.

Exit status: 0 recommendation made, 3 no confident match, 2 usage error.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASHKEEL = re.compile(r"[ً-ْـ]")
LAYER_NAMES = {"01": "business identity", "02": "strategy", "03": "customers and market",
               "04": "operations", "05": "knowledge and data", "06": "authority and governance",
               "07": "memory and learning"}
LAYER_NAMES_AR = {"01": "هوية المنشأة", "02": "الاستراتيجية", "03": "العملاء والسوق",
                  "04": "العمليات", "05": "المعرفة والبيانات", "06": "الصلاحيات والحوكمة",
                  "07": "الذاكرة والتعلم"}


def norm(text: str) -> str:
    text = TASHKEEL.sub("", text)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي")):
        text = text.replace(a, b)
    return " " + re.sub(r"[^\w.\-]+", " ", text).strip().casefold() + " "


def hits(text: str, keywords: list) -> list:
    """Keywords found in text. Single short Latin words must match a word start."""
    found = []
    for k in keywords:
        nk = norm(k).strip()
        if not nk:
            continue
        if re.fullmatch(r"[a-z]{1,4}", nk):
            if re.search(r"(?<!\w)" + re.escape(nk) + r"(?!\w)", text):
                found.append(k)
        elif nk in text:
            found.append(k)
    return found


def load_registry(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: cannot read {path}: {e}", file=sys.stderr)
        sys.exit(2)


def context_gaps(ctx: Path | None, layers: list) -> list:
    """For each layer the skill reads: missing, unfilled (placeholders), or ready."""
    out = []
    for layer in layers:
        if ctx is None:
            out.append({"layer": layer, "status": "unknown"})
            continue
        files = sorted(ctx.glob(f"{layer}-*.md"))
        if not files:
            out.append({"layer": layer, "status": "missing"})
            continue
        text = files[0].read_text(encoding="utf-8")
        n = len(re.findall(r"\{\{.*?\}\}", text))
        out.append({"layer": layer, "status": "unfilled" if n else "ready", "placeholders": n,
                    "file": str(files[0])})
    return out


NO_MATCH = ("No skill matched. Describe the outcome you want (for example a tested idea, a financial "
            "model, a launch plan, an agent you can trust) or start with founder-context.")
NO_MATCH_AR = ("لم تطابق أي مهارة. صِف النتيجة التي تريدها (مثل فكرة مختبَرة، أو نموذج مالي، أو خطة إطلاق، "
               "أو وكيل يمكن الوثوق به)، أو ابدأ بمهارة founder-context.")
# Arabic labels as in workflows/00-venture-lifecycle.ar.md (stages) and README.ar.md (dimensions).
STAGE_AR = {"discover": "الاكتشاف", "validate": "التحقق", "design": "التصميم", "build": "البناء",
            "launch": "الإطلاق", "operate": "التشغيل", "scale": "التوسع"}
DIMENSION_AR = {"think": "التفكير", "design": "التصميم", "build": "البناء", "operate": "التشغيل",
                "govern": "الحوكمة", "scale": "التوسع"}


def route(objective: str, reg: dict, ctx: Path | None, lang: str, top: int) -> dict:
    text = norm(objective)
    scored = []
    for s in reg["skills"]:
        found = hits(text, s["keywords"]["en"]) + hits(text, s["keywords"]["ar"])
        # Longer phrases are stronger signals than single words.
        score = sum(1 + norm(k).strip().count(" ") for k in found)
        scored.append((score, s, found))
    scored.sort(key=lambda x: (-x[0], reg["skills"].index(x[1])))
    stage_scores = {}
    for stage, kw in reg["stages"].items():
        stage_scores[stage] = len(hits(text, kw["en"]) + hits(text, kw["ar"]))
    best_score, best, matched = scored[0]
    if best_score == 0:
        return {"objective": objective, "confident": False,
                "message": NO_MATCH_AR if lang == "ar" else NO_MATCH}
    stage = max(stage_scores, key=lambda k: (stage_scores[k], k in best["stages"]))
    if stage_scores[stage] == 0 or stage not in best["stages"]:
        stage = best["stages"][0]
    workflows = {w["id"]: w for w in reg["workflows"]}
    wf = best.get("workflow")
    next_wf = workflows[wf]["next"] if wf and wf in workflows else None
    suffix = ".ar.md" if lang == "ar" else ".en.md"
    templates = [t if t.endswith(".json") else t + suffix for t in best["templates"]]
    gaps = context_gaps(ctx, best["context_layers"])
    return {
        "objective": objective, "confident": best_score >= 2 or len(matched) >= 2,
        "stage": stage, "dimension": best["dimension"], "outcome": best["outcome_ar" if lang == "ar" else "outcome"],
        "skill": best["name"], "matched": matched,
        "alternatives": [{"skill": s["name"], "score": sc} for sc, s, _ in scored[1:top] if sc > 0],
        "context": gaps, "templates": templates,
        "founder_decisions": best["founder_decisions_ar" if lang == "ar" else "founder_decisions"],
        "workflow": wf, "next_workflow": next_wf,
    }


def render(r: dict, lang: str) -> str:
    if not r.get("skill"):
        return r["message"]
    ar = lang == "ar"
    names = LAYER_NAMES_AR if ar else LAYER_NAMES
    status = ({"missing": "غير موجودة", "unfilled": "فيها حقول لم تُملأ", "ready": "جاهزة",
               "unknown": "لم تُفحص (أضف --context)"} if ar else
              {"missing": "missing", "unfilled": "has unfilled fields", "ready": "ready",
               "unknown": "not checked (pass --context)"})
    L = (["المرحلة", "النتيجة المطلوبة", "المهارة المقترحة", "السياق اللازم", "القوالب",
          "قرارات للمؤسس وحده", "مسار العمل", "المسار التالي", "بدائل",
          "يقترح الموجّه ويجهّز فقط؛ لا يعتمد أي قرار."] if ar else
         ["Stage", "Outcome", "Recommended skill", "Context it needs", "Templates to prepare",
          "Decisions only the founder makes", "Workflow", "Next workflow", "Also consider",
          "The router recommends and prepares; it approves nothing."])
    stage, dim = (STAGE_AR[r["stage"]], DIMENSION_AR[r["dimension"]]) if ar else (r["stage"], r["dimension"])
    lines = [f"{L[0]}: {stage} ({dim})", f"{L[1]}: {r['outcome']}",
             f"{L[2]}: {r['skill']}  (skills/{r['skill']}/SKILL.md)"]
    if r["alternatives"]:
        lines.append(f"{L[8]}: " + ", ".join(a["skill"] for a in r["alternatives"]))
    if r["context"]:
        lines.append(f"{L[3]}:")
        for g in r["context"]:
            extra = f", {g['placeholders']}" if g.get("placeholders") else ""
            lines.append(f"  - {g['layer']} {names[g['layer']]}: {status[g['status']]}{extra}")
    lines.append(f"{L[4]}:")
    lines += [f"  - {t}" for t in r["templates"]]
    lines.append(f"{L[5]}:")
    lines += [f"  - {d}" for d in r["founder_decisions"]]
    if r["workflow"]:
        lines.append(f"{L[6]}: workflows/{r['workflow']}{'.ar.md' if ar else '.en.md'}")
    if r["next_workflow"]:
        lines.append(f"{L[7]}: workflows/{r['next_workflow']}{'.ar.md' if ar else '.en.md'}")
    lines += ["", L[9]]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("objective", help="what the founder wants to achieve, in English or Arabic")
    ap.add_argument("--context", help="context pack folder to check for gaps")
    ap.add_argument("--lang", choices=["en", "ar"], help="output language (default: from the objective)")
    ap.add_argument("--registry", default=str(ROOT / "registry.json"))
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--format", choices=["text", "json"], default="text")
    args = ap.parse_args(argv)
    if not args.objective.strip():
        print("error: give an objective", file=sys.stderr)
        return 2
    lang = args.lang or ("ar" if re.search(r"[؀-ۿ]", args.objective) else "en")
    ctx = Path(args.context) if args.context else None
    if ctx is not None and not ctx.is_dir():
        print(f"error: not a directory: {ctx}", file=sys.stderr)
        return 2
    r = route(args.objective, load_registry(Path(args.registry)), ctx, lang, args.top)
    print(json.dumps(r, ensure_ascii=False, indent=2) if args.format == "json" else render(r, lang))
    return 0 if r.get("skill") else 3


if __name__ == "__main__":
    sys.exit(main())

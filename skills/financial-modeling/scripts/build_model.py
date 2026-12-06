#!/usr/bin/env python3
"""Build a monthly startup financial model from an assumptions file.

Usage:
    python build_model.py assumptions.json [--out model] [--lang en|ar] [--no-xlsx]

Writes:
    <out>.md    summary, unit economics and warnings (always)
    <out>.csv   month-by-month figures (always)
    <out>.xlsx  workbook with live formulas (when openpyxl is installed)

The workbook recalculates when you change the Assumptions sheet. The .md and
.csv are computed in Python with the same logic, so the two can be compared.

Two optional blocks extend the model without changing it when absent:
    ai_operations  agent execution costs per task (inference, tools, human
                   review, manual work), fixed agent platform and evaluation
                   costs, and one-off automation builds. Adds cost per
                   successful outcome (CPSO), gross margin after AI costs and
                   margin-compression checks.
    scenarios      named sets of overrides (for example downside, upside, or
                   human-intensive, hybrid, agent-intensive), each built in
                   full and compared in one table.
A sensitivity table (each main driver moved 20% against the plan) is always
written to the summary.

Exit status: 0 built, 1 built with blocking warnings (cash runs out), 2 bad input.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

REQUIRED = [
    "company", "currency", "start", "months", "starting_cash",
    "new_customers_month_1", "new_customer_growth", "monthly_churn",
    "revenue_per_customer", "gross_margin", "acquisition_cost_per_customer",
    "other_opex_month_1", "other_opex_growth", "team", "funding",
]
RATES = ["new_customer_growth", "monthly_churn", "gross_margin", "other_opex_growth"]
AI_REQUIRED = ["tasks_per_customer_month", "task_success_rate", "inference_cost_per_task"]
AI_DEFAULTS = {
    "inference_cost_change_monthly": 0.0, "tool_cost_per_task": 0.0,
    "review_share": 0.0, "review_minutes_per_task": 0.0, "human_cost_per_hour": 0.0,
    "manual_share": 0.0, "manual_minutes_per_task": 0.0, "manual_success_rate": 1.0,
    "platform_cost_month": 0.0, "evaluation_cost_month": 0.0, "automation_build": [],
}
AI_RATES = ["task_success_rate", "review_share", "manual_share", "manual_success_rate"]
AI_KEYS = ["tasks_per_customer_month", "task_success_rate", "inference_cost_per_task",
           "inference_cost_change_monthly", "tool_cost_per_task", "review_share",
           "review_minutes_per_task", "human_cost_per_hour", "manual_share",
           "manual_minutes_per_task", "manual_success_rate", "platform_cost_month",
           "evaluation_cost_month"]
SENSITIVITY = ["new_customer_growth", "monthly_churn", "revenue_per_customer",
               "gross_margin", "acquisition_cost_per_customer"]

L = {
    "en": {
        "sheets": ["Assumptions", "Team", "Funding", "Monthly", "Summary"],
        "assump": ["Company", "Currency", "First month", "Starting cash",
                   "New customers in month 1", "Monthly growth in new customers",
                   "Monthly churn", "Monthly revenue per customer", "Gross margin",
                   "Acquisition cost per customer", "Other operating costs in month 1",
                   "Monthly growth in other operating costs"],
        "item": "Item", "value": "Value",
        "team": ["Role", "Monthly cost", "Start month"],
        "funding": ["Month", "Amount", "Label"],
        "monthly": ["Month", "Period", "New customers", "Churned customers",
                    "Customers at month end", "Revenue", "Cost of revenue",
                    "Gross profit", "Acquisition spend", "Payroll",
                    "Other operating costs", "Operating result", "Funding received",
                    "Cash at month end", "Break-even flag", "Cash-out flag"],
        "year": "Year", "metric": "Metric",
        "sum": ["Revenue", "Gross profit", "Operating result", "Funding received",
                "Customers at year end", "Cash at year end"],
        "ue": ["Lifetime value per customer", "Lifetime value to acquisition cost",
               "Payback on acquisition cost (months)", "First break-even month",
               "Lowest cash balance", "Month of lowest cash", "First month cash is negative"],
        "na": "none", "span": "{months} months from {start}, in {cur}.",
        "title": "Financial model summary", "years": "Yearly summary",
        "unit": "Unit economics and cash", "warn": "Checks", "ok": "No warnings.",
        "note": "Figures are projections built from the assumptions file. They are not a forecast audited by anyone, and not financial advice.",
        "ai_assump": ["Tasks per customer per month", "Agent task success rate",
                      "Inference cost per task", "Monthly change in inference cost per task",
                      "Tool and API cost per task", "Share of agent tasks reviewed by a person",
                      "Review minutes per task", "Human cost per hour", "Share of tasks done manually",
                      "Minutes per manual task", "Manual task success rate",
                      "Agent platform and hosting per month", "Evaluation and maintenance per month"],
        "ai_cols": ["Tasks", "Successful tasks", "AI execution cost", "AI fixed cost"],
        "build": ["Build month", "Build amount"],
        "ai_title": "AI operating economics",
        "ai_rows": ["Tasks in the final month", "Successful tasks in the final month",
                    "Cost per successful outcome, execution only (final month)",
                    "Cost per successful outcome, including platform and evaluation (final month)",
                    "Gross margin before AI execution costs", "Gross margin after AI execution costs (final year)",
                    "AI execution cost as a share of revenue (final year)",
                    "Successful tasks per hour of human review and manual work (final month)",
                    "One-off automation build cost"],
        "scen_title": "Scenarios", "scen": "Scenario", "base": "base plan",
        "scen_cols": ["Revenue in the final month", "Gross margin, final year", "Lowest cash",
                      "First negative cash month", "First break-even month", "CPSO, final month"],
        "sens_title": "Sensitivity", "sens_note": "Each driver moved 20% in the unfavourable and favourable direction, the rest held at plan.",
        "sens_cols": ["Driver", "Change", "Lowest cash", "Cash at the end", "First negative cash month"],
        "drivers": {"new_customer_growth": "New-customer growth", "monthly_churn": "Monthly churn",
                    "revenue_per_customer": "Revenue per customer", "gross_margin": "Gross margin",
                    "acquisition_cost_per_customer": "Acquisition cost",
                    "inference_cost_per_task": "Inference cost per task",
                    "task_success_rate": "Agent task success rate"},
    },
    "ar": {
        "sheets": ["الافتراضات", "الفريق", "التمويل", "الشهري", "الملخص"],
        "assump": ["المنشأة", "العملة", "الشهر الأول", "النقد الافتتاحي",
                   "العملاء الجدد في الشهر الأول", "النمو الشهري للعملاء الجدد",
                   "التسرب الشهري", "الإيراد الشهري لكل عميل", "هامش الربح الإجمالي",
                   "كلفة الاستحواذ لكل عميل", "المصروفات التشغيلية الأخرى في الشهر الأول",
                   "النمو الشهري للمصروفات التشغيلية الأخرى"],
        "item": "البند", "value": "القيمة",
        "team": ["الدور", "الكلفة الشهرية", "شهر البدء"],
        "funding": ["الشهر", "المبلغ", "البيان"],
        "monthly": ["الشهر", "الفترة", "العملاء الجدد", "العملاء المتسربون",
                    "العملاء نهاية الشهر", "الإيراد", "كلفة الإيراد",
                    "الربح الإجمالي", "إنفاق الاستحواذ", "الرواتب",
                    "مصروفات تشغيلية أخرى", "النتيجة التشغيلية", "التمويل المستلم",
                    "النقد نهاية الشهر", "مؤشر التعادل", "مؤشر نفاد النقد"],
        "year": "السنة", "metric": "المؤشر",
        "sum": ["الإيراد", "الربح الإجمالي", "النتيجة التشغيلية", "التمويل المستلم",
                "العملاء نهاية السنة", "النقد نهاية السنة"],
        "ue": ["القيمة الدائمة للعميل", "نسبة القيمة الدائمة إلى كلفة الاستحواذ",
               "مدة استرداد كلفة الاستحواذ (بالأشهر)", "أول شهر تعادل",
               "أدنى رصيد نقدي", "شهر أدنى رصيد نقدي", "أول شهر يصبح فيه النقد سالبًا"],
        "na": "لا يوجد", "span": "{months} شهرًا ابتداءً من {start}، بعملة {cur}.",
        "title": "ملخص النموذج المالي", "years": "الملخص السنوي",
        "unit": "اقتصاديات الوحدة والنقد", "warn": "الفحوص", "ok": "لا توجد تنبيهات.",
        "note": "الأرقام توقعات مبنية على ملف الافتراضات. ليست توقعات مدققة وليست استشارة مالية.",
        "ai_assump": ["المهام لكل عميل شهريًا", "نسبة نجاح مهام الوكيل",
                      "كلفة الاستدلال لكل مهمة", "التغير الشهري في كلفة الاستدلال لكل مهمة",
                      "كلفة الأدوات والواجهات البرمجية لكل مهمة", "نسبة مهام الوكيل التي يراجعها إنسان",
                      "دقائق المراجعة لكل مهمة", "كلفة ساعة العمل البشري", "نسبة المهام المنفذة يدويًا",
                      "دقائق المهمة اليدوية", "نسبة نجاح المهام اليدوية",
                      "منصة الوكلاء والاستضافة شهريًا", "التقييم والصيانة شهريًا"],
        "ai_cols": ["المهام", "المهام الناجحة", "كلفة تنفيذ الذكاء الاصطناعي", "الكلفة الثابتة للذكاء الاصطناعي"],
        "build": ["شهر البناء", "مبلغ البناء"],
        "ai_title": "اقتصاديات التشغيل بالذكاء الاصطناعي",
        "ai_rows": ["المهام في الشهر الأخير", "المهام الناجحة في الشهر الأخير",
                    "كلفة النتيجة الناجحة، التنفيذ فقط (الشهر الأخير)",
                    "كلفة النتيجة الناجحة شاملة المنصة والتقييم (الشهر الأخير)",
                    "هامش الربح الإجمالي قبل كلفة تنفيذ الذكاء الاصطناعي",
                    "هامش الربح الإجمالي بعد كلفة تنفيذ الذكاء الاصطناعي (السنة الأخيرة)",
                    "كلفة تنفيذ الذكاء الاصطناعي نسبةً إلى الإيراد (السنة الأخيرة)",
                    "المهام الناجحة لكل ساعة مراجعة أو عمل يدوي (الشهر الأخير)",
                    "كلفة بناء الأتمتة لمرة واحدة"],
        "scen_title": "السيناريوهات", "scen": "السيناريو", "base": "الخطة الأساسية",
        "scen_cols": ["إيراد الشهر الأخير", "هامش الربح الإجمالي، السنة الأخيرة", "أدنى رصيد نقدي",
                      "أول شهر يصبح فيه النقد سالبًا", "أول شهر تعادل", "كلفة النتيجة الناجحة، الشهر الأخير"],
        "sens_title": "تحليل الحساسية", "sens_note": "يُحرَّك كل محرك بنسبة 20% في الاتجاه غير المواتي ثم المواتي، مع تثبيت بقية الافتراضات على الخطة.",
        "sens_cols": ["المحرك", "التغيير", "أدنى رصيد نقدي", "النقد في النهاية", "أول شهر يصبح فيه النقد سالبًا"],
        "drivers": {"new_customer_growth": "نمو العملاء الجدد", "monthly_churn": "التسرب الشهري",
                    "revenue_per_customer": "الإيراد لكل عميل", "gross_margin": "هامش الربح الإجمالي",
                    "acquisition_cost_per_customer": "كلفة الاستحواذ",
                    "inference_cost_per_task": "كلفة الاستدلال لكل مهمة",
                    "task_success_rate": "نسبة نجاح مهام الوكيل"},
    },
}


def fail(msg: str):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(2)


def load(path: Path) -> dict:
    try:
        a = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        fail(f"cannot read {path}: {e}")
    a = validate(a)
    scen = a.get("scenarios", {})
    if not isinstance(scen, dict):
        fail("scenarios must be an object of name: overrides")
    for name, over in scen.items():
        if not isinstance(over, dict):
            fail(f"scenario '{name}' must be an object of overrides")
        validate(apply_overrides(a, over), f"scenario '{name}': ")
    return a


def apply_overrides(a: dict, over: dict) -> dict:
    """Copy a with over applied; ai_operations is merged one level deep."""
    b = {k: v for k, v in a.items() if k != "scenarios"}
    for k, v in over.items():
        if k == "ai_operations" and isinstance(v, dict) and isinstance(b.get(k), dict):
            b[k] = {**b[k], **v}
        else:
            b[k] = v
    return b


def validate(a: dict, where: str = "") -> dict:
    def fail(msg):  # noqa: shadow to prefix scenario names
        globals()["fail"](where + msg)
    missing = [k for k in REQUIRED if k not in a]
    if missing:
        fail("missing fields: " + ", ".join(missing))
    for k in RATES:
        if not isinstance(a[k], (int, float)) or not 0 <= a[k] <= 1:
            fail(f"{k} must be a decimal between 0 and 1 (0.03 means 3%), got {a[k]!r}")
    if not isinstance(a["months"], int) or not 12 <= a["months"] <= 60:
        fail("months must be a whole number from 12 to 60")
    try:
        y, m = (int(x) for x in str(a["start"]).split("-"))
        assert 1 <= m <= 12
    except Exception:
        fail("start must look like 2027-01")
    for t in a["team"]:
        if not {"role", "monthly_cost", "start_month"} <= set(t):
            fail("each team entry needs role, monthly_cost, start_month")
    for f in a["funding"]:
        if not {"month", "amount"} <= set(f):
            fail("each funding entry needs month and amount")
    for k in ["starting_cash", "new_customers_month_1", "revenue_per_customer",
              "acquisition_cost_per_customer", "other_opex_month_1"]:
        if not isinstance(a[k], (int, float)) or a[k] < 0:
            fail(f"{k} must be a number, zero or more")
    if "ai_operations" in a:
        ai = a["ai_operations"]
        if not isinstance(ai, dict):
            fail("ai_operations must be an object")
        miss = [k for k in AI_REQUIRED if k not in ai]
        if miss:
            fail("ai_operations is missing: " + ", ".join(miss))
        unknown = set(ai) - set(AI_REQUIRED) - set(AI_DEFAULTS)
        if unknown:
            fail("ai_operations has unknown fields: " + ", ".join(sorted(unknown)))
        ai = {**AI_DEFAULTS, **ai}
        for k in AI_RATES:
            if not isinstance(ai[k], (int, float)) or not 0 <= ai[k] <= 1:
                fail(f"ai_operations.{k} must be a decimal between 0 and 1, got {ai[k]!r}")
        if not -1 < ai["inference_cost_change_monthly"] <= 1:
            fail("ai_operations.inference_cost_change_monthly must be above -1 and at most 1 (-0.02 means 2% cheaper each month)")
        for k in AI_KEYS:
            if k in AI_RATES or k == "inference_cost_change_monthly":
                continue
            if not isinstance(ai[k], (int, float)) or ai[k] < 0:
                fail(f"ai_operations.{k} must be a number, zero or more")
        for b in ai["automation_build"]:
            if not isinstance(b, dict) or not {"month", "amount"} <= set(b):
                fail("each ai_operations.automation_build entry needs month and amount")
        a = {**a, "ai_operations": ai}
    return a


def period(start: str, i: int) -> str:
    y, m = (int(x) for x in start.split("-"))
    m0 = (m - 1) + (i - 1)
    return f"{y + m0 // 12}-{m0 % 12 + 1:02d}"


def ai_month(ai: dict, customers: float, i: int) -> list:
    """[tasks, successes, execution cost, fixed cost, human hours] for month i."""
    tasks = customers * ai["tasks_per_customer_month"]
    manual = tasks * ai["manual_share"]
    agent = tasks - manual
    successes = agent * ai["task_success_rate"] + manual * ai["manual_success_rate"]
    per_task = ai["inference_cost_per_task"] * (1 + ai["inference_cost_change_monthly"]) ** (i - 1)
    hours = (agent * ai["review_share"] * ai["review_minutes_per_task"]
             + manual * ai["manual_minutes_per_task"]) / 60
    execution = agent * (per_task + ai["tool_cost_per_task"]) + hours * ai["human_cost_per_hour"]
    fixed = (ai["platform_cost_month"] + ai["evaluation_cost_month"]
             + sum(b["amount"] for b in ai["automation_build"] if b["month"] == i))
    return [tasks, successes, execution, fixed, hours]


def compute(a: dict) -> list:
    """Monthly rows. Columns 0-13 as in the CSV; with ai_operations, 14-18 hold
    tasks, successful tasks, AI execution cost, AI fixed cost and human hours."""
    rows, customers, cash = [], 0.0, float(a["starting_cash"])
    ai = a.get("ai_operations")
    for i in range(1, a["months"] + 1):
        new = a["new_customers_month_1"] * (1 + a["new_customer_growth"]) ** (i - 1)
        churned = customers * a["monthly_churn"]
        customers = customers - churned + new
        revenue = customers * a["revenue_per_customer"]
        cogs = revenue * (1 - a["gross_margin"])
        extra = ai_month(ai, customers, i) if ai else []
        gross = revenue - cogs - (extra[2] if ai else 0)
        acq = new * a["acquisition_cost_per_customer"]
        payroll = sum(t["monthly_cost"] for t in a["team"] if t["start_month"] <= i)
        opex = a["other_opex_month_1"] * (1 + a["other_opex_growth"]) ** (i - 1)
        result = gross - acq - payroll - opex - (extra[3] if ai else 0)
        funding = sum(f["amount"] for f in a["funding"] if f["month"] == i)
        cash = cash + result + funding
        rows.append([i, period(a["start"], i), new, churned, customers, revenue, cogs,
                     gross, acq, payroll, opex, result, funding, cash] + extra)
    return rows


def ai_metrics(a: dict, rows: list) -> dict | None:
    ai = a.get("ai_operations")
    if not ai:
        return None
    last, year = rows[-1], rows[-12:]
    rev = sum(r[5] for r in year)
    succ = last[15]
    return {
        "tasks": last[14], "successes": succ,
        "cpso": last[16] / succ if succ else None,
        "cpso_loaded": (last[16] + ai["platform_cost_month"] + ai["evaluation_cost_month"]) / succ if succ else None,
        "gm_before": a["gross_margin"],
        "gm_after": sum(r[7] for r in year) / rev if rev else None,
        "ai_share": sum(r[16] for r in year) / rev if rev else None,
        "per_hour": succ / last[18] if last[18] else None,
        "build": sum(b["amount"] for b in ai["automation_build"]),
    }


def metrics(a: dict, rows: list) -> dict:
    margin_per_customer = a["revenue_per_customer"] * a["gross_margin"]
    ltv = margin_per_customer / a["monthly_churn"] if a["monthly_churn"] else None
    cac = a["acquisition_cost_per_customer"]
    cash = [r[13] for r in rows]
    low = min(cash)
    return {
        "ltv": ltv,
        "ltv_cac": (ltv / cac) if (ltv is not None and cac) else None,
        "payback": (cac / margin_per_customer) if margin_per_customer else None,
        "breakeven": next((r[0] for r in rows if r[11] >= 0), None),
        "low_cash": low,
        "low_month": rows[cash.index(low)][0],
        "cash_out": next((r[0] for r in rows if r[13] < 0), None),
    }


def yearly(rows: list) -> list:
    out = []
    for y in range((len(rows) + 11) // 12):
        chunk = rows[y * 12:(y + 1) * 12]
        out.append([sum(r[5] for r in chunk), sum(r[7] for r in chunk),
                    sum(r[11] for r in chunk), sum(r[12] for r in chunk),
                    chunk[-1][4], chunk[-1][13]])
    return out


def checks(a: dict, rows: list, m: dict, lang: str) -> list:
    """Return (blocking, text) pairs."""
    ar = lang == "ar"
    out = []
    cur = a["currency"]
    if m["cash_out"]:
        out.append((True,
            f"النقد يصبح سالبًا في الشهر {m['cash_out']}. الخطة غير ممولة: زد التمويل أو أخّر التوظيف أو خفّض المصروفات."
            if ar else
            f"Cash turns negative in month {m['cash_out']}. The plan is not funded: raise more, delay hires or cut costs."))
    churn = a["monthly_churn"]
    if churn >= 0.05:
        yr = 1 - (1 - churn) ** 12
        out.append((False,
            f"التسرب الشهري {churn:.1%} يعني خسارة {yr:.0%} من العملاء خلال سنة. عالج الاحتفاظ قبل الإنفاق على النمو."
            if ar else
            f"Monthly churn of {churn:.1%} loses {yr:.0%} of customers within a year. Fix retention before spending on growth."))
    if churn == 0:
        out.append((False,
            "التسرب صفر. لا توجد منشأة بلا تسرب؛ استخدم رقمًا مرصودًا أو افتراضًا متحفظًا."
            if ar else
            "Churn is zero. No business keeps every customer; use an observed figure or a cautious assumption."))
    if m["ltv_cac"] is not None and m["ltv_cac"] < 3:
        out.append((False,
            f"نسبة القيمة الدائمة إلى كلفة الاستحواذ {m['ltv_cac']:.1f}، وهي دون 3. كل عميل جديد يعيد أقل مما يُعدّ مريحًا."
            if ar else
            f"Lifetime value is {m['ltv_cac']:.1f} times acquisition cost, below 3. Each new customer returns less than is usually considered comfortable."))
    if m["payback"] is not None and m["payback"] > 18:
        out.append((False,
            f"استرداد كلفة الاستحواذ يستغرق {m['payback']:.0f} شهرًا. النمو سيستهلك النقد أسرع مما يولّده."
            if ar else
            f"Acquisition cost takes {m['payback']:.0f} months to pay back. Growth will consume cash faster than it produces it."))
    g = a["new_customer_growth"]
    if g > 0.10:
        mult = (1 + g) ** (a["months"] - 1)
        out.append((False,
            f"نمو شهري {g:.0%} في العملاء الجدد طوال {a['months']} شهرًا يعني مضاعفة الاستحواذ الشهري {mult:.0f} مرة. تحقق من أن القناة تتحمل ذلك."
            if ar else
            f"New-customer growth of {g:.0%} a month for {a['months']} months multiplies monthly acquisition {mult:.0f} times. Check that the channel can carry it."))
    am = ai_metrics(a, rows)
    if am and am["gm_after"] is not None:
        drop = am["gm_before"] - am["gm_after"]
        if drop > 0.10:
            out.append((False,
                f"كلفة تنفيذ الذكاء الاصطناعي تخفض هامش الربح الإجمالي من {am['gm_before']:.0%} إلى {am['gm_after']:.0%} في السنة الأخيرة. راجع كلفة المهمة ونسبة المراجعة واختيار النموذج قبل التسعير."
                if ar else
                f"AI execution costs cut gross margin from {am['gm_before']:.0%} to {am['gm_after']:.0%} in the final year. Review cost per task, review share and model choice before setting prices."))
        if am["gm_after"] < 0:
            out.append((True,
                "كل عميل يكلّف في التنفيذ أكثر مما يدفع. النموذج يخسر مع كل عميل جديد."
                if ar else
                "Each customer costs more to serve than it pays. The model loses money on every new customer."))
    ai = a.get("ai_operations")
    if ai and ai["inference_cost_change_monthly"] < -0.05:
        out.append((False,
            f"افتراض انخفاض كلفة الاستدلال {abs(ai['inference_cost_change_monthly']):.0%} شهريًا متفائل؛ اختبر الخطة دون هذا الانخفاض."
            if ar else
            f"Inference cost falling {abs(ai['inference_cost_change_monthly']):.0%} a month is an optimistic assumption; test the plan without it."))
    if ai and ai["task_success_rate"] < 0.8 and ai["manual_share"] < 1:
        out.append((False,
            f"نجاح مهام الوكيل {ai['task_success_rate']:.0%} فقط؛ المهام الفاشلة تُدفع كلفتها ولا تنتج قيمة، وغالبًا تحتاج إعادة عمل بشرية غير محسوبة هنا."
            if ar else
            f"Agent tasks succeed only {ai['task_success_rate']:.0%} of the time; failed tasks are paid for, produce nothing, and usually need human rework not counted here."))
    if a["gross_margin"] > 0.9 and not ai:
        out.append((False,
            "هامش الربح الإجمالي فوق 90%. تأكد من إدراج كلفة استخدام النماذج والاستضافة والدعم ضمن كلفة الإيراد."
            if ar else
            "Gross margin is above 90%. Confirm that model usage, hosting and support costs are inside cost of revenue."))
    if a["acquisition_cost_per_customer"] == 0:
        out.append((False,
            "كلفة الاستحواذ صفر. حتى القنوات المجانية تستهلك وقتًا مدفوعًا."
            if ar else
            "Acquisition cost is zero. Even free channels consume paid time."))
    end_customers = rows[-1][4]
    out.append((False,
        f"للمطابقة: النموذج يفترض {end_customers:,.0f} عميلًا وإيرادًا شهريًا {rows[-1][5]:,.0f} {cur} في الشهر {a['months']}. قارن ذلك بالحصة السوقية الممكنة."
        if ar else
        f"For cross-checking: the model implies {end_customers:,.0f} customers and {rows[-1][5]:,.0f} {cur} monthly revenue in month {a['months']}. Compare with your obtainable market."))
    return out


def fmt(v, digits=0):
    return "" if v is None else f"{v:,.{digits}f}"


def write_csv(path: Path, rows: list, lang: str):
    ai = len(rows[0]) > 14
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(L[lang]["monthly"][:14] + (L[lang]["ai_cols"] if ai else []))
        for r in rows:
            w.writerow(r[:2] + [round(x, 2) for x in r[2:18 if ai else 14]])


def outcome(a: dict) -> dict:
    """Headline figures for one full build, used by scenarios and sensitivity."""
    rows = compute(a)
    m = metrics(a, rows)
    year = rows[-12:]
    rev = sum(r[5] for r in year)
    am = ai_metrics(a, rows)
    return {"revenue_last": rows[-1][5], "gm_year": sum(r[7] for r in year) / rev if rev else None,
            "low_cash": m["low_cash"], "cash_end": rows[-1][13], "cash_out": m["cash_out"],
            "breakeven": m["breakeven"], "cpso": am["cpso"] if am else None}


def nudge(a: dict, key: str, factor: float) -> dict:
    """Move one driver by factor; rates stay within 0 and 1."""
    if key in AI_KEYS:
        ai = dict(a["ai_operations"])
        v = ai[key] * factor
        ai[key] = min(1.0, v) if key in AI_RATES else v
        return {**a, "ai_operations": ai}
    v = a[key] * factor
    return {**a, key: min(1.0, v) if key in RATES else v}


def sensitivity(a: dict) -> list:
    """(driver, signed change, outcome) for each driver moved 20% both ways.
    Unfavourable first: higher churn and costs, lower growth, price, margin, success."""
    keys = list(SENSITIVITY)
    if a.get("ai_operations"):
        keys += ["inference_cost_per_task", "task_success_rate"]
    bad_up = {"monthly_churn", "acquisition_cost_per_customer", "inference_cost_per_task"}
    out = []
    for k in keys:
        for sign in (1, -1):
            factor = 1 + 0.2 * (sign if k in bad_up else -sign)
            out.append((k, factor - 1, outcome(nudge(a, k, factor))))
    return out


def write_md(path: Path, a: dict, rows: list, m: dict, warnings: list, lang: str,
             scenarios: list = (), sens: list = ()):
    t = L[lang]
    ys = yearly(rows)
    cur = a["currency"]
    out = [f"# {t['title']}: {a['company']}", "",
           t["span"].format(months=a["months"], start=a["start"], cur=cur), "",
           f"## {t['years']}", "",
           "| " + t["metric"] + " | " + " | ".join(f"{t['year']} {i + 1}" for i in range(len(ys))) + " |",
           "|---|" + "---:|" * len(ys)]
    for k, name in enumerate(t["sum"]):
        out.append(f"| {name} | " + " | ".join(fmt(y[k]) for y in ys) + " |")
    na = t["na"]
    vals = [fmt(m["ltv"]) or na, fmt(m["ltv_cac"], 1) or na, fmt(m["payback"], 1) or na,
            str(m["breakeven"] or na), fmt(m["low_cash"]), str(m["low_month"]),
            str(m["cash_out"] or na)]
    out += ["", f"## {t['unit']}", "", f"| {t['metric']} | {t['value']} |", "|---|---:|"]
    out += [f"| {n} | {v} |" for n, v in zip(t["ue"], vals)]
    am = ai_metrics(a, rows)
    if am:
        pct = lambda v: "" if v is None else f"{v:.1%}"
        ai_vals = [fmt(am["tasks"]), fmt(am["successes"]), fmt(am["cpso"], 2), fmt(am["cpso_loaded"], 2),
                   pct(am["gm_before"]), pct(am["gm_after"]), pct(am["ai_share"]),
                   fmt(am["per_hour"], 1) or na, fmt(am["build"])]
        out += ["", f"## {t['ai_title']}", "", f"| {t['metric']} | {t['value']} |", "|---|---:|"]
        out += [f"| {n} | {v} |" for n, v in zip(t["ai_rows"], ai_vals)]
    if scenarios:
        cols = t["scen_cols"] if am else t["scen_cols"][:-1]
        out += ["", f"## {t['scen_title']}", "",
                f"| {t['scen']} | " + " | ".join(cols) + " |", "|---|" + "---:|" * len(cols)]
        for name, o in [(t["base"], outcome(a))] + scenarios:
            cells = [fmt(o["revenue_last"]), "" if o["gm_year"] is None else f"{o['gm_year']:.1%}",
                     fmt(o["low_cash"]), str(o["cash_out"] or na), str(o["breakeven"] or na)]
            if am:
                cells.append(fmt(o["cpso"], 2) or na)
            out.append(f"| {name} | " + " | ".join(cells) + " |")
    if sens:
        out += ["", f"## {t['sens_title']}", "", t["sens_note"], "",
                "| " + " | ".join(t["sens_cols"]) + " |", "|---|---:|---:|---:|---:|"]
        for k, ch, o in sens:
            out.append(f"| {t['drivers'][k]} | {ch:+.0%} | {fmt(o['low_cash'])} | {fmt(o['cash_end'])} | {o['cash_out'] or na} |")
    out += ["", f"## {t['warn']}", ""]
    out += [f"- {'**' if b else ''}{w}{'**' if b else ''}" for b, w in warnings] or [t["ok"]]
    out += ["", t["note"], ""]
    path.write_text("\n".join(out), encoding="utf-8")


def write_xlsx(path: Path, a: dict, lang: str) -> bool:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter as col
    except ImportError:
        return False
    t = L[lang]
    sa, st, sf, sm, ss = t["sheets"]
    q = lambda name: f"'{name}'"
    n = a["months"]
    last = n + 1
    rtl = lang == "ar"
    head_font = Font(bold=True, color="FFFFFF")
    head_fill = PatternFill("solid", fgColor="1F3A5F")
    input_fill = PatternFill("solid", fgColor="FFF4CC")

    def header(ws, labels, row=1):
        for c, label in enumerate(labels, 1):
            cell = ws.cell(row=row, column=c, value=label)
            cell.font, cell.fill = head_font, head_fill
            cell.alignment = Alignment(wrap_text=True, vertical="center")
        ws.freeze_panes = ws.cell(row=row + 1, column=1)
        ws.sheet_view.rightToLeft = rtl

    wb = Workbook()
    ws = wb.active
    ws.title = sa
    header(ws, [t["item"], t["value"]])
    keys = ["company", "currency", "start", "starting_cash", "new_customers_month_1",
            "new_customer_growth", "monthly_churn", "revenue_per_customer", "gross_margin",
            "acquisition_cost_per_customer", "other_opex_month_1", "other_opex_growth"]
    for r, (label, key) in enumerate(zip(t["assump"], keys), 2):
        ws.cell(row=r, column=1, value=label)
        c = ws.cell(row=r, column=2, value=a[key])
        c.fill = input_fill
        if key in RATES:
            c.number_format = "0.0%"
        elif isinstance(a[key], (int, float)):
            c.number_format = "#,##0"
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 44, 18
    A = lambda r: f"{q(sa)}!$B${r}"
    CASH0, NEW1, GROW, CHURN, ARPA, GM, CAC, OPEX1, OPEXG = (A(r) for r in range(5, 14))
    ai = a.get("ai_operations")
    if ai:
        for r, (label, key) in enumerate(zip(t["ai_assump"], AI_KEYS), 14):
            ws.cell(row=r, column=1, value=label)
            c = ws.cell(row=r, column=2, value=ai[key])
            c.fill = input_fill
            c.number_format = ("0.0%" if key in AI_RATES or key == "inference_cost_change_monthly"
                               else "#,##0.00")
        for c_, label in enumerate(t["build"], 4):
            cell = ws.cell(row=1, column=c_, value=label)
            cell.font, cell.fill = head_font, head_fill
        for r, b in enumerate(ai["automation_build"], 2):
            ws.cell(row=r, column=4, value=b["month"]).fill = input_fill
            c = ws.cell(row=r, column=5, value=b["amount"])
            c.fill, c.number_format = input_fill, "#,##0"
        ws.column_dimensions["D"].width = ws.column_dimensions["E"].width = 16
        (TPC, SR, INF, INFCH, TOOL, RS, RMIN, HC, MS, MMIN, MSR, PLAT, EVAL) = (A(r) for r in range(14, 27))
        BUILD_M, BUILD_A = f"{q(sa)}!$D$2:$D$200", f"{q(sa)}!$E$2:$E$200"

    wt = wb.create_sheet(st)
    header(wt, t["team"])
    for r, m_ in enumerate(a["team"], 2):
        wt.cell(row=r, column=1, value=m_["role"])
        wt.cell(row=r, column=2, value=m_["monthly_cost"]).number_format = "#,##0"
        wt.cell(row=r, column=3, value=m_["start_month"])
        for c in (2, 3):
            wt.cell(row=r, column=c).fill = input_fill
    wt.column_dimensions["A"].width = 28
    wt.column_dimensions["B"].width = wt.column_dimensions["C"].width = 16

    wf = wb.create_sheet(sf)
    header(wf, t["funding"])
    for r, f_ in enumerate(a["funding"], 2):
        wf.cell(row=r, column=1, value=f_["month"]).fill = input_fill
        c = wf.cell(row=r, column=2, value=f_["amount"])
        c.fill, c.number_format = input_fill, "#,##0"
        wf.cell(row=r, column=3, value=f_.get("label", ""))
    wf.column_dimensions["B"].width, wf.column_dimensions["C"].width = 16, 30

    wm = wb.create_sheet(sm)
    header(wm, t["monthly"] + (t["ai_cols"] if ai else []))
    for i in range(1, n + 1):
        r = i + 1
        p = r - 1
        wm.cell(row=r, column=1, value=i)
        wm.cell(row=r, column=2, value=period(a["start"], i))
        f = {
            3: f"={NEW1}*(1+{GROW})^(A{r}-1)",
            4: "=0" if i == 1 else f"=E{p}*{CHURN}",
            5: f"=C{r}" if i == 1 else f"=E{p}-D{r}+C{r}",
            6: f"=E{r}*{ARPA}",
            7: f"=F{r}*(1-{GM})",
            8: f"=F{r}-G{r}",
            9: f"=C{r}*{CAC}",
            10: f"=SUMIF({q(st)}!$C$2:$C$200,\"<=\"&A{r},{q(st)}!$B$2:$B$200)",
            11: f"={OPEX1}*(1+{OPEXG})^(A{r}-1)",
            12: f"=H{r}-I{r}-J{r}-K{r}",
            13: f"=SUMIF({q(sf)}!$A$2:$A$200,A{r},{q(sf)}!$B$2:$B$200)",
            14: (f"={CASH0}+L{r}+M{r}" if i == 1 else f"=N{p}+L{r}+M{r}"),
            15: f"=IF(L{r}>=0,A{r},\"\")",
            16: f"=IF(N{r}<0,A{r},\"\")",
        }
        if ai:
            agent = f"Q{r}*(1-{MS})"
            f[17] = f"=E{r}*{TPC}"
            f[18] = f"={agent}*{SR}+Q{r}*{MS}*{MSR}"
            f[19] = (f"={agent}*({INF}*(1+{INFCH})^(A{r}-1)+{TOOL})"
                     f"+({agent}*{RS}*{RMIN}+Q{r}*{MS}*{MMIN})/60*{HC}")
            f[20] = f"={PLAT}+{EVAL}+SUMIF({BUILD_M},A{r},{BUILD_A})"
            f[8] = f"=F{r}-G{r}-S{r}"
            f[12] = f"=H{r}-I{r}-J{r}-K{r}-T{r}"
        for c, formula in f.items():
            cell = wm.cell(row=r, column=c, value=formula)
            if c <= 14 or c >= 17:
                cell.number_format = "#,##0"
    for c in range(1, 21 if ai else 17):
        wm.column_dimensions[col(c)].width = 15
    wm.row_dimensions[1].height = 34
    M = lambda letter: f"{q(sm)}!${letter}$2:${letter}${last}"

    wsu = wb.create_sheet(ss)
    years = (n + 11) // 12
    header(wsu, [t["metric"]] + [f"{t['year']} {y + 1}" for y in range(years)])
    cols = ["F", "H", "L", "M"]
    for k, name in enumerate(t["sum"]):
        r = k + 2
        wsu.cell(row=r, column=1, value=name)
        for y in range(years):
            lo, hi = y * 12 + 1, min((y + 1) * 12, n)
            if k < 4:
                v = (f"=SUMIFS({M(cols[k])},{M('A')},\">={lo}\",{M('A')},\"<={hi}\")")
            else:
                v = f"={q(sm)}!{'E' if k == 4 else 'N'}{hi + 1}"
            wsu.cell(row=r, column=y + 2, value=v).number_format = "#,##0"
    base = len(t["sum"]) + 4
    hcell = wsu.cell(row=base - 1, column=1, value=t["unit"])
    hcell.font = Font(bold=True)
    na = t["na"]
    ue = [
        (f"=IF({CHURN}=0,\"{na}\",{ARPA}*{GM}/{CHURN})", "#,##0"),
        (f"=IF(OR({CHURN}=0,{CAC}=0),\"{na}\",{ARPA}*{GM}/{CHURN}/{CAC})", "0.0"),
        (f"=IF({ARPA}*{GM}=0,\"{na}\",{CAC}/({ARPA}*{GM}))", "0.0"),
        (f"=IF(COUNT({M('O')})=0,\"{na}\",MIN({M('O')}))", "0"),
        (f"=MIN({M('N')})", "#,##0"),
        (f"=INDEX({M('A')},MATCH(MIN({M('N')}),{M('N')},0))", "0"),
        (f"=IF(COUNT({M('P')})=0,\"{na}\",MIN({M('P')}))", "0"),
    ]
    names = list(t["ue"])
    if ai:
        names += t["ai_rows"][2:4]
        ue += [(f"=IF({q(sm)}!R{last}=0,\"{na}\",{q(sm)}!S{last}/{q(sm)}!R{last})", "#,##0.00"),
               (f"=IF({q(sm)}!R{last}=0,\"{na}\",({q(sm)}!S{last}+{PLAT}+{EVAL})/{q(sm)}!R{last})", "#,##0.00")]
    for k, (name, (formula, nf)) in enumerate(zip(names, ue)):
        wsu.cell(row=base + k, column=1, value=name)
        wsu.cell(row=base + k, column=2, value=formula).number_format = nf
    wsu.column_dimensions["A"].width = 46
    for y in range(years):
        wsu.column_dimensions[col(y + 2)].width = 18
    wb.move_sheet(ss, offset=-4)
    wb.save(path)
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("assumptions")
    ap.add_argument("--out", default="model", help="output path without extension")
    ap.add_argument("--lang", choices=["en", "ar"], default="en")
    ap.add_argument("--no-xlsx", action="store_true")
    ap.add_argument("--no-sensitivity", action="store_true", help="leave the sensitivity table out")
    args = ap.parse_args(argv)

    a = load(Path(args.assumptions))
    rows = compute(a)
    m = metrics(a, rows)
    warnings = checks(a, rows, m, args.lang)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    ext = lambda e: out.parent / (out.name + e)   # keeps dots in names such as model.ar
    write_csv(ext(".csv"), rows, args.lang)
    scen = [(name, outcome(apply_overrides(a, over) if "ai_operations" not in over
                           else validate(apply_overrides(a, over))))
            for name, over in a.get("scenarios", {}).items()]
    sens = [] if args.no_sensitivity else sensitivity(a)
    write_md(ext(".md"), a, rows, m, warnings, args.lang, scen, sens)
    made = [ext(".md"), ext(".csv")]
    if not args.no_xlsx:
        if write_xlsx(ext(".xlsx"), a, args.lang):
            made.append(ext(".xlsx"))
        else:
            print("note: openpyxl is not installed, so no .xlsx was written "
                  "(pip install openpyxl)", file=sys.stderr)
    print("wrote " + ", ".join(str(p) for p in made))
    for blocking, w in warnings:
        print(("BLOCKING: " if blocking else "check: ") + w)
    return 1 if any(b for b, _ in warnings) else 0


if __name__ == "__main__":
    sys.exit(main())

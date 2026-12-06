# Financial model summary: Mawja with AI operating costs (fictional example)

36 months from 2027-01, in SAR.

## Yearly summary

| Metric | Year 1 | Year 2 | Year 3 |
|---|---:|---:|---:|
| Revenue | 338,119 | 1,347,820 | 3,468,247 |
| Gross profit | 263,542 | 1,057,490 | 2,738,388 |
| Operating result | -736,737 | -508,297 | 413,516 |
| Funding received | 2,000,000 | 0 | 0 |
| Customers at year end | 128 | 381 | 928 |
| Cash at year end | 1,763,263 | 1,254,966 | 1,668,482 |

## Unit economics and cash

| Metric | Value |
|---|---:|
| Lifetime value per customer | 15,480 |
| Lifetime value to acquisition cost | 8.6 |
| Payback on acquisition cost (months) | 4.7 |
| First break-even month | 27 |
| Lowest cash balance | 2,362 |
| Month of lowest cash | 8 |
| First month cash is negative | none |

## AI operating economics

| Metric | Value |
|---|---:|
| Tasks in the final month | 37,127 |
| Successful tasks in the final month | 34,528 |
| Cost per successful outcome, execution only (final month) | 0.83 |
| Cost per successful outcome, including platform and evaluation (final month) | 0.91 |
| Gross margin before AI execution costs | 86.0% |
| Gross margin after AI execution costs (final year) | 79.0% |
| AI execution cost as a share of revenue (final year) | 7.0% |
| Successful tasks per hour of human review and manual work (final month) | 186.0 |
| One-off automation build cost | 20,000 |

## Scenarios

| Scenario | Revenue in the final month | Gross margin, final year | Lowest cash | First negative cash month | First break-even month | CPSO, final month |
|---|---:|---:|---:|---:|---:|---:|
| base plan | 417,676 | 79.0% | 2,362 | none | 27 | 0.83 |
| downside | 233,555 | 78.9% | 4,827 | none | 33 | 0.83 |
| upside | 712,408 | 79.0% | -1,657 | 8 | 25 | 0.83 |
| human-intensive | 417,676 | 49.0% | -40,012 | 8 | none | 4.27 |
| agent-intensive | 417,676 | 80.8% | 5,070 | none | 27 | 0.60 |

## Sensitivity

Each driver moved 20% in the unfavourable and favourable direction, the rest held at plan.

| Driver | Change | Lowest cash | Cash at the end | First negative cash month |
|---|---:|---:|---:|---:|
| New-customer growth | -20% | 5,766 | 1,397,989 | none |
| New-customer growth | +20% | -1,284 | 1,980,415 | 8 |
| Monthly churn | +20% | 1,153 | 1,516,164 | none |
| Monthly churn | -20% | 3,590 | 1,831,194 | none |
| Revenue per customer | -20% | -22,584 | 781,962 | 8 |
| Revenue per customer | +20% | 27,309 | 2,555,002 | none |
| Gross margin | -20% | -22,584 | 781,962 | 8 |
| Gross margin | +20% | 22,668 | 2,390,068 | none |
| Acquisition cost | +20% | -27,186 | 1,239,611 | 8 |
| Acquisition cost | -20% | 31,911 | 2,097,353 | none |
| Inference cost per task | +20% | 887 | 1,625,917 | none |
| Inference cost per task | -20% | 3,837 | 1,711,048 | none |
| Agent task success rate | -20% | 2,362 | 1,668,482 | none |
| Agent task success rate | +20% | 2,362 | 1,668,482 | none |

## Checks

- For cross-checking: the model implies 928 customers and 417,676 SAR monthly revenue in month 36. Compare with your obtainable market.

Figures are projections built from the assumptions file. They are not a forecast audited by anyone, and not financial advice.

---
name: quant-rank
description: Rank the complete local LeetCode catalog for investment research, portfolio analysis, market risk and quantitative research. Refresh both pools, compare profiles and build coverage-aware practice sets.
---

# Quant Rank

**Default invocation refreshes both complete rankings and practice sets.** Run from leet-rank with Python 3.11+ and the existing local catalog. No API key or job search. Do not fetch data, send records externally or spend credits. Get approval before paid calls.

```sh
.venv/bin/python skills/quant-rank/scripts/rank.py
```

Start from the work description. Identify the security, investment decision, data availability, deliverable and evaluation. Include analysts whose work informs an investment, allocation or risk decision. Follow the [investment rubric](references/rubric.md) and [shared scoring guide](../PREPARATION.md). Direct borrower underwriting and loan performance to [fintech-rank](../fintech-rank/SKILL.md). Explain mixed work by deliverable. A supplied posting can clarify responsibilities.

Default to the pooled view. For a described specialty, select a view or explain the mix inferred from the description. Use these optional flags on the command above.

- `--view portfolio` selects a single profile. Alternatives are `investment` and `quant`.
- `--mix investment=75,portfolio=15,quant=10` changes only the investment pool mix. Copy [the config](references/profiles.json) and pass `--config PATH` to change dimensions or targets. Use `--out DIR` to retain alternate runs.
- `--history PATH` accepts a JSON object such as `{"217":{"mastery":0.95}}` for both plans.

Read `reports/catalog/validation.json` first. Confirm both exports match all 4,143 distinct IDs. Link both review pages (`fintech.md`, `quant.md`) and `quant.csv` and `fintech.csv`. Focus the explanation on `quant_practice.json`. Report targets, counts, gaps, why a lower-ranked problem entered and a separate investment exercise. Read `assessments.jsonl` by ID for the operation and method. Distinguish reviewed tasks from provisional estimates. A score cannot establish interview frequency, hiring probability or investment performance.

Only use `--pilot` for explicit pilot checks. For new local reviews use the [review protocol](references/rubric.md) and prioritize `review_queue.csv`. See [validation](references/validation.md).

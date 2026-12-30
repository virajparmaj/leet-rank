---
name: fintech-rank
description: Rank the complete local LeetCode catalog for applied ML in fraud, lending, credit scoring and loan monitoring. Refresh both pools, explain preparation tradeoffs and build coverage-aware practice sets.
---

# Fintech Rank

**Default invocation refreshes both complete rankings and practice sets.** Run from leet-rank with Python 3.11+ and the existing local catalog. No API key or job search. Do not fetch data, send records externally or spend credits. Get approval before paid calls.

```sh
.venv/bin/python skills/fintech-rank/scripts/rank.py
```

Use a profile description alone. Summarize the decision, information cutoff, label delay, errors and constraints. Follow the [applied ML rubric](references/rubric.md) and [shared scoring guide](../PREPARATION.md). Classify borrower decisions and ongoing loan-book risk here. Direct investment or market risk work to [quant-rank](../quant-rank/SKILL.md). Explain mixed work using its deliverables. Postings can clarify tasks if supplied.

Default to the pooled view. For a described specialty, select a view or state the mix you inferred before interpreting it. Use these optional flags on the command above.

- `--view underwriting` selects a single profile. Alternatives are `fraud` and `monitoring`.
- `--mix fraud=75,underwriting=15,monitoring=10` changes only the applied ML mix. Copy [the config](config/rubric.json) and pass `--config PATH` to change dimensions or targets. Use `--out DIR` to retain alternate runs.
- `--history PATH` accepts a JSON object like `{"217":{"mastery":0.95},"185":{"solved":true,"minutes":48,"failed_attempts":1}}` for both plans.

Read `reports/catalog/validation.json` first. Confirm both exports match all 4,143 distinct IDs. Link both review pages (`fintech.md`, `quant.md`) and `fintech.csv` and `quant.csv`. Focus the explanation on `fintech_practice.json`. Report targets, counts, gaps, why a lower-ranked problem entered and which model drill to do alongside it. Read `assessments.jsonl` by ID for the operation and method. Distinguish reviewed tasks from provisional cohort estimates. Never treat a score as interview frequency or hiring probability.

Only use `--pilot` for explicit pilot checks. For new local reviews use the [review protocol](references/rubric.md) and prioritize `review_queue.csv`. See [validation](references/validation.md).

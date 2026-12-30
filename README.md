# Leet Rank

## My Fintech + Quant study plan

Both lists cover the same 250 problems.

- [Solve order](study-plan/solve-order.md) groups the problems into 25 blocks with prerequisites, review rules, and a 200-problem checkpoint.
- [Importance ranking](study-plan/importance.md) shows the combined scores and each problem's position in the solve order.

## Individual track rankings

Open a list to see the **25-problem practice order** and **top 50 by score**. Each problem links directly to LeetCode.

| List | Focus | Full local ranking |
|---|---|---|
| [Fintech Rank](reports/catalog/fintech.md) | Fraud, underwriting, loan monitoring | `reports/catalog/fintech.csv` |
| [Quant Rank](reports/catalog/quant.md) | Investment research, portfolios, quantitative research | `reports/catalog/quant.csv` |

Each list covers 4,143 problems. Practice draws from 121 reviewed problems and balances skills and difficulty. The other 4,022 scores are provisional topic estimates.

## Refresh both lists offline

From the repository root with Python 3.11+ and the verified local snapshot, run once.

```sh
python3 skills/rank_catalog.py
```

This refreshes the pages, CSVs, practice plans, review queue and validation in `reports/catalog/`. No API key is needed. For experiments, append `--out reports/custom` to keep the default lists intact.

## Find your way around

- **Current results** live in `reports/catalog/`. Only the two Markdown pages are included in Git. Open the local CSVs in a spreadsheet to search or filter all problems.
- **Scoring and review** are explained in [Preparation](skills/PREPARATION.md) and [Validation](skills/VALIDATION.md). The [Fintech](skills/fintech-rank/SKILL.md) and [Quant](skills/quant-rank/SKILL.md) skills add pool-specific options. `.agents/skills/` links to these same folders.
- **Local experiments** live in `reports/pilots/`. Older runs and the dated Fintech study guide are in `reports/archive/` and stay frozen.
- **Source data** lives in `data/`. The commands below are for setup, validation and fetching a snapshot. Ranking currently expects the verified 4,143-ID catalog.

## Install and test

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest tests skills/fintech-rank/tests
python -m unittest discover -s skills/quant-rank/scripts
```

Use your installed Python executable if it is newer than 3.11. The tests use mocked HTTP responses throughout and consume zero API credits.

## Configure the API key

```sh
cp -n .env.example .env
chmod 600 .env
```

Open `.env` locally and set `APISH_KEY` to your API.SH key. An existing environment variable takes precedence. Git ignores `.env`, the virtual environment, and generated data and local reports except the two review pages.

## Fetch, resume, validate, and refresh

| Task | Command |
| --- | --- |
| Fetch or resume the catalog | `leet-rank-fetch` |
| Validate the published snapshot offline | `leet-rank-validate` |
| Start a fresh snapshot | `leet-rank-fetch --refresh` |

The first response determines the page count. With 4,143 problems at 100 per page, expect 42 calls. The 50-request cap applies per run, including retries. Set `--max-requests` to a smaller number to cap spending further. The report estimates at most one credit per attempt. Actual billing can differ. [API.SH LeetCode API and pricing](https://api.sh/leetcode-api)

Fetch saves response bodies as they arrive and records each attempt before sending it. On restart it reads the saved pages and requests the next missing page. A fully published snapshot is reused until you refresh it. If the API changes totals mid-fetch or returns overlapping pages, the fetch stops and retains the raw responses for inspection. Use `--refresh` to start a separate snapshot after a source inconsistency. Resume an interrupted refresh with the plain fetch command.

## Outputs and validation

- `data/raw/<snapshot>/page-*.json` contains the original JSON response bodies and snapshot history.
- `data/processed/leetcode_master.json` contains a JSON array in API order. `data/processed/leetcode_master.jsonl` contains the same records, one per line. Both retain all problem fields and the original URLs.
- `reports/retrieval_report.json` names the published raw snapshot and records the source, timestamps, page and problem counts, request attempts, estimated credits, and validation results.

Fetch requests problem-number ordering with `order_by=id` and omits all filters, including `category`. Pagination and unique counts are checked against the API-reported total. The validation report also checks a known problem from each of Algorithms, Database, Shell, Concurrency, JavaScript, and pandas. These examples verify category representation in the same unfiltered download. Completeness is measured against the API's total. [Problem list parameters](https://openany.si/leetcode/leetcode-problem-list-api/) · [LeetCode problem categories](https://leetcode.com/problemset/)

Validation checks unique IDs and slugs, required problem fields, difficulty, acceptance rates supplied by the API, topic lists, and premium/free representation. The summary reports missing and invalid fields, duplicate IDs and slugs, and distributions. Topic counts measure how many problems carry each tag. Offline validation also compares both exports with the raw records to catch missing or altered metadata. A failed refresh keeps the published dataset available and preserves its own raw responses. A metadata validation failure writes details to `failed-validation.json` in the affected raw snapshot.

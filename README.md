# Leet Rank

Retrieve the LeetCode problem catalog from API.SH and verify a local snapshot. Run the commands below from the repository root on macOS or Linux with Python 3.11 or newer.

## Install and test

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest
```

Use your installed Python executable if it is newer than 3.11. The tests use mocked HTTP responses throughout and consume zero API credits.

## Configure the API key

```sh
cp -n .env.example .env
chmod 600 .env
```

Open `.env` locally and set `APISH_KEY` to your API.SH key. An existing environment variable takes precedence. Git ignores `.env`, the virtual environment, and generated data and reports.

## Fetch, resume, validate, and refresh

| Task | Command |
| --- | --- |
| Fetch the catalog | `leet-rank-fetch` |
| Resume an interrupted fetch | `leet-rank-fetch` |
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

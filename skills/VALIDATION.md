# Audit and reproducibility

## Before revision

The applied rubric mixed twelve title columns, assigning 22% to interview fit, 24% to task, 14% to concept, 12% to transfer, 4% to breadth, 9% to foundations, 6% to reasoning and 9% to speed. Interview reports could raise scores. Its novelty and prerequisite planner tracked repetition but imposed no skill or difficulty targets.

The investment rubric mixed twelve roles and four study views. It applied eight weights per view, then multiplied the entire result by 0.35 + 0.1625 × role affinity. This discounted transferable learning along with work relevance. Family and cluster limits did not ensure coverage. Both now use six decision profiles across two pools, a common three-component rubric and explicit allocation targets. See [scoring and assumptions](PREPARATION.md).

The old investment practice set included 12 metadata-only cards in its first 25. **Frequency 10 × impact 4 = 40** under the new reviewed-practice requirement. The default run reproduced this each time, and almost half the set needed verification before study. Catalog ranking now retains provisional estimates and practice excludes them. No deferred findings.

## Calibration on identical inputs

The [comparison script](compare_pilots.py) runs both pilots on the same 20 reviewed IDs under two mixes each. Ranks below are within those 20. For applied ML the mix changes from 40/35/25 to 75/15/10 in fraud, underwriting, monitoring order. For investing it changes from 30/35/35 to 75/15/10 in investment, portfolio, quant order.

| ID and task | Applied default → custom rank | Investing default → custom rank | Reason |
|---|---:|---:|---|
| #981 predecessor lookup | 1 → 4 | 1 → 1 | Release timing matters across both pools. |
| #239 rolling maximum | 8 → 3 | 9 → 15 | Event velocity is closer to live fraud scoring than issuer valuation. |
| #184 all group leaders | 18 → 17 | 18 → 8 | The operation preserves all top peers. |
| #303 static range sums | 14 → 15 | 6 → 10 | Additive return contributions transfer more directly to portfolio work. |
| #1934 confirmation rate | 7 → 8 | 14 → 17 | Retaining the eligible applicant population matters for underwriting. |
| #2890 wide to long | 17 → 18 | 10 → 4 | A quarterly issuer history is a close adaptation. |

All four ten-problem sets met every small-sample target. #398 ranked 15th in the default applied comparison but entered second for streaming state and random sampling. The changed applied mix replaced #56 with #239. Investment selections changed order while keeping the same ten members. The complete results are in `reports/pilots/comparison.json` after the comparison run.

## Full snapshot

Both exported rankings contain the same 4,143 distinct IDs as the verified local JSONL. Of those, 121 have statement support and 4,022 are provisional. The 25-item sets use the shared reviewed union. Values below are actual / minimum.

| Check | Applied ML | Investing |
|---|---|---|
| Easy, medium, hard | 9/5, 13/12, 3/2 | 9/5, 14/12, 2/2 |
| SQL, temporal, sampling | 10/5, 11/4, 3/2 | 10/5, 10/4, 2/2 |
| Other skill targets | rates 3/2, state 8/4 | ranking 4/3, aggregation 6/3 |
| Profile specialists in mix order | 6/2, 3/2, 8/2 | 2/2, 5/2, 10/2 |
| Missing places or unmet targets | 0 | 0 |

Applied #1141 entered fourth despite rank 353. It practices daily distinct counts under an inclusive cutoff and covers easy SQL, time and monitoring together. Investment #1341 entered fifth despite rank 50 for independent peer rankings and period filtering. Local checks exercise those two boundaries plus #398, #981 and #1093. Separate drills remain necessary for model calibration and drift, valuation, attribution and backtesting.

## Reproduce locally

```sh
.venv/bin/leet-rank-validate
.venv/bin/python skills/compare_pilots.py
python3 skills/rank_catalog.py
.venv/bin/python -m pytest -q tests skills/fintech-rank/tests
.venv/bin/python -m unittest discover -s skills/quant-rank/scripts
```

The [catalog test](../tests/test_catalog_rank.py) runs both default entry points in the same temporary output directory, checks byte equality and cache reuse, recomputes every score and coverage count, changes mix and weights without rebuilding, and verifies an intentionally infeasible goal reports its deficit. No result measures learning gains or hiring outcomes.

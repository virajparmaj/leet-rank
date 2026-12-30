# Research and decisions about securities and portfolios

Describe the recommendation, portfolio action or signal test. Include fundamental and quantitative analysts when their output informs that decision. [Config](profiles.json) holds profile descriptions, percentages, coverage goals and drills. The defaults are expert judgment for this learner. [Shared scoring and allocation](../../PREPARATION.md) defines the anchors.

| Profile and default | Decision and available data | What to build and how to evaluate |
|---|---|---|
| Investment research 30% | Recommend or avoid a security using filings, guidance, peers and prices available on the thesis date. | Reconcile financial statements, forecast operating drivers, compare multiples and value cash flows. Defend catalysts, downside and thesis invalidation in a memo. Check assumptions, sensitivity and subsequent forecast errors. |
| Portfolio analysis and risk 35% | Explain performance, change weights or hedge exposures using dated holdings, flows, corporate actions, benchmark constituents and observable prices. | Chain returns, attribute active performance, estimate factor exposures and covariance. Reconcile attribution to active return, stress losses, test tracking error and inspect constraints, turnover and costs. |
| Quantitative research 35% | Decide if a systematic signal merits testing or capital using a point-in-time universe, released predictors and executable prices. | Form features and forward labels with a defined horizon. Compare baselines walk-forward, check dependence and multiple tests, and evaluate stability, drawdowns and returns net of realistic execution. |

Portfolio and quant research receive equal shares because both draw on this learner's time series and statistical computing. Investment research retains a substantial share for analyst preparation even though valuation and writing need separate drills. A trading or engineering title adds no weight on its own.

## Operational boundaries

- #184 retrieves all tied group leaders. Direct ratings are 4/2/3 in table order. It supports screening a peer set. Defending a valuation also needs comparable business models and normalized earnings.
- #303 subtracts static prefixes, rated 2/4/4 for additive contributions and event windows. Raw simple returns need compounding. #121 is a hindsight difference. Inverting the sign helps with absolute drawdown, while relative drawdown needs a running peak and division. #188 supplies no predictive evidence.
- #528 draws from a supplied distribution. Verify ticket boundaries, then separately justify the scenario law. #239 maintains trailing highs. A backtest also needs lagged formation, exits, costs and an untouched test period.

See the [local evidence register](evidence.psv). Entries code and eng support factor alignment and temporal joins, emp and cvx support return paths and moment estimation, bout covers benchmark data integrity and fi covers fundamental research. The [research snapshot](research.md) preserves limitations. None establishes the frequency of a particular exercise.

## Review protocol

Start from a statement with a locator and known constraints. Record the task, comparator, chosen method, invariant, costs, numeric risks, edge case, implementation tradeoff, application and limitation in a [review card](reviews.jsonl). Select a [family](taxonomy.psv) and cluster by the reusable invariant. Historical rating vectors are optional and ignored. Leave evidence empty if absent. A/B require exact or equivalent reports with matching constraints, C denotes a broad topic, D a work operation, E inference and F missing support. A solution check requires implementation and verification. Metadata alone stays provisional.

For a scoped queue use `--pilot --data PATH --out DIR`, then add `--cards PATH --judgments PATH` and resume using `next.jsonl`. Copy the input hash, rerun for the method-bound review hash and complete the [preparation judgment](preparation.jsonl). See the [pilot schema](output.schema.json) and [shared update procedure](../../PREPARATION.md). On the 46 cross-checked cards, the newer local statement support supersedes the original metadata-only limitation for the task alone. Method and optimality claims still require their own checks.

# Applied ML for fraud, credit and lending

Start with the decision to be made and what the model could know at that instant. [Config](../config/rubric.json) holds the executable percentages, profile descriptions, practice targets and drills. The defaults below are expert judgment for this learner. [Shared scoring and allocation](../../PREPARATION.md) defines all anchors.

| Profile and default | Decision and available data | What to build and how to evaluate |
|---|---|---|
| Fraud 40% | Allow, challenge, review or decline an event using received history and current request features. Disputes may arrive weeks later. | Fit a rare-event model against a rule baseline. Expire events, link devices and handle imbalance. Replay chronologically with a label gap. Compare precision at review capacity, recall and prevented loss against false declines, customer friction and latency. |
| Underwriting 35% | Approve, price or set a limit using application-time bureau and cash-flow data. Define default over a fixed horizon. Observe repayment mainly for accepted applicants. | Build point-in-time features and compare logistic and tree baselines. Check discrimination and calibration out of time by vintage and subgroup. At each cutoff weigh lost good borrowers against probability of default × loss given default × exposure. Discuss reject selection and explanations. |
| Loan monitoring 25% | Rescore an existing borrower or flag model deterioration at a statement cutoff. Balances and prior payments are known. Subsequent arrears and cures can be censored. | Build account-month panels, predict state transitions and compare vintages at equal age. Check calibration, drift, exposure-weighted misses and contact capacity. Test intervention effects separately from prediction. |

Fraud has the largest share for online decisions and asymmetric errors. Origination gets nearly as much for feature timing and calibration. Monitoring has a smaller dedicated share because it reuses both pipelines. All three require modeling. A general payment reconciliation job enters only to the extent it supports these decisions.

## Operational boundaries

- #933 expires ordered requests at an inclusive cutoff. Direct ratings are 4/1/1 in table order. It handles velocity, leaving delayed labels, late arrivals and threshold choice for a replay. #1169 uses future neighbors and belongs in a retrospective rule audit.
- #175 preserves missing right-hand rows. Its 3/4/3 ratings reflect the value of keeping applicants without bureau matches. Fit a missingness-aware baseline separately. #981 retrieves the latest eligible value, but a valid feature needs release time and backfill rules.
- #550 supplies a denominator and equal follow-up horizon for cohorts. Compare predicted versus realized default by age separately. #1321 assumes calendar completeness. Inject a missing day and distinguish missing ingestion from true zero activity.

The [local evidence register](evidence.jsonl) supports the operational context through VEL and NET for velocity and links, ASOF for historical availability, LAG for delayed validation, K and CUT for capacity and thresholds, and JAV for loan monitoring. These references do not establish use of particular problems. The [research snapshot](research.md) retains historical evidence and limitations.

## Review protocol

Use original metadata JSONL and [assessments](../sample/assessments.jsonl) keyed by numeric string ID. Read the task and a permitted solution or derive one from the statement. Describe operation, constraints, comparator, state, invariant, error case, costs, actual [concepts](../config/concepts.psv), operational adaptation, limitation and meaningful prerequisite IDs. Keep sources empty when absent. The old numerical review fields are optional and ignored. Level 1 stays unverified. Level 2 requires a statement and method for scoring. Level 3 adds a reproducible implementation check. Historical level 4 adds separate report context with no scoring bonus.

For a scoped queue, pass `--pilot --catalog PATH --assessments PATH --judgments PATH --out DIR` with empty review files initially. Use the hashes from `results.json` pending rows. After recording the task, rerun for the method-bound review hash and fill the [preparation judgment](../sample/preparation.jsonl). See the [pilot schema](../config/results.schema.json) and [shared update procedure](../../PREPARATION.md). Preserve existing raw data.

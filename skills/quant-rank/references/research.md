# Evidence and scope

Historical evidence snapshot. For current profiles, scoring and allocation use the [work rubric](rubric.md) and [shared guide](../../PREPARATION.md). Earlier title weights and recommendations below are archival only.

Research snapshot, 16 December 2026 US Central. See [57 source records and URLs](evidence.psv). Filter by the first field for the IDs below. This is a purposive sample across employer types, guided by the candidate's target roles. No vacancy count, random sample or claim of current availability. Dates refer to the interview, publication, posting or explicitly named cohort. ? means unknown. A cohort year does not date the source.

## Interpretation

- Use recent US entry-level, role-matched primary evidence first. Primary means the organization, direct technical artifact or employer job page supports the stated scope. Secondary includes mirrored postings, university guidance and commentary. Anecdotes are individual self-reports subject to unverifiable identity, stage recall and outcome selection. Some evidence is limited to publicly indexed text. A reported topic is weaker than a documented question.
- Deduplicate on employer, role, geography, time, task and stage sequence, then compare text. Keep one Acadian Handshake listing, one Glassdoor SQL account across overlapping result pages, one clean Princeton URL and the specific Two Sigma candidate page instead of its WSO index. Count multiple stages of one candidate once. Do not infer the anonymous QuantNet employer or count the three firms in a Reddit title as independent. OCERS versions show historical continuity, not two independent employers. Never sum reports into scores.
- Algorithm reports overrepresent large trading shops and SWE. Role, seniority, cohort, country and posting age can be confounded. Specialist, non-US, archived and senior postings give context only. Public managers publish more process detail than small firms. Smaller-shop coverage includes OSAM, Alpha Architect, a Kivi interview anecdote and a public pension analytics employer. Their scale and hiring are not assumed equivalent. Refresh a stale or indirect source before claiming a current process.
- For new reports separate OA, live code, probability puzzle, derivation, research presentation, investment case and job duty. Save paraphrases and URLs only. Check whether an alleged exact match has the same target, input restrictions and permitted operations. No pilot problem has verified exact or equivalent interview occurrence. Never equate a public exercise with a live question.

## Interview evidence and calibration

[Two Sigma](https://www.twosigma.com/interviewing-for-quantitative-research-modeling/) separates exploration, algorithms and statistical or subject discussion. [Citadel](https://www.citadel.com/careers/career-perspectives/our-quantitative-research-interview-process/) identifies programming and research reasoning in campus QR. Acadian's Boston intern account (gla) separates a coding screen from statistics and live coding. The unnamed quant (qn) describes a probability proof. Kivi (lc1) illustrates constrained allocation rather than a known LeetCode ID. Princeton (uni) adds finance vocabulary and mental practice.

[Jane Street trading](https://www.janestreet.com/trading-interviews/) supports probability, analysis and possible code. Its [card exercises](https://www.janestreet.com/probability-playing-cards/) motivate conditional expectation, symmetry and random walks. IMC and Optiver (im, op) show why the assessment track matters. SIG, DRW and Akuna (sig, dr, ak) describe games, project coding and arithmetic in different work contexts. The retired Jane Street engineering exercise (test) and Two Sigma SWE guide (dev) inform engineering practice only. The HRT account (red) adds anecdotal quant-dev screening context.

The older BlackRock accounts (gl1, pa, wso1) cover SQL, duration, economics and risk reasoning. They offer limited evidence for today's coding format. Fidelity (ws1) describes a prepared pitch. Assign SQL value from work such as [OCERS](https://www.ocers.org/sites/main/files/job_description_-_investment_analyst_investment_analyst_portfolio_analytics_0.pdf) data cleaning and Addepar feed reconciliation (ad) alongside the older interview evidence. The OCERS description supports the workflow, without establishing a specific SQL requirement.

## What to study outside the ranked pool

The columns give qualitative LeetCode support for part of preparation. The third column records historical role rationales. A high tier remains relative to the available practice pool.

| Profile | Support | Reason and separate preparation |
|---|---|---|
| qr | substantial coding, partial research | ts, cit, aq, man1. Derive estimator properties, inference, power, regularization and regression diagnostics. Defend a walk-forward credit-spread forecast against a simple baseline. |
| systematic | useful implementation | ac, man, raf, cub, wq, de. Test factor decay, neutralization, multiple testing, realistic fills, trading costs, delistings and point-in-time universes. |
| investment | limited to data work | nt21, fi, sp. Read filings, construct a macro or credit thesis, model scenarios and communicate benchmark-relative results. |
| analytics | substantial data practice | bout, old, vg, ss21, fs. Reconcile holdings, chain returns, build attribution, explain residuals and benchmark decisions. |
| construction | partial | bt, smaller, dim, man1. Solve constrained mean–variance optimization, inspect KKT conditions, covariance shrinkage, turnover and infeasibility. |
| risk | useful computational subset | blk, ms, wso1. Explain duration, convexity, sensitivities, concentration, attribution and scenario losses to a PM. |
| quant_risk | partial numerical practice | blk, risk, cvx. Compare historical and simulated VaR and expected shortfall, test calibration, convergence and tail assumptions. |
| data | substantial manipulation | fd, ad, bl, cub. Audit revisions, missingness, cross-validation, drift and feature leakage in alternative data. |
| equity | narrow | mor, fi, ws1, za. Link statements, forecast earnings, choose peers, build a DCF, defend catalysts, downside and a stock pitch. |
| dev | substantial algorithm practice | qd, dev, red. Also study profiling, memory, testing, concurrency, distributed systems and data contracts. |
| trading_research | partial | dr, dim, book. Model market microstructure, order flow, fill assumptions, latency and execution shortfall. Validate a funding signal across venues. |
| trader | useful discrete reasoning | tr, jpdf1, sig, ak. Practice conditional pricing, game theory, mental arithmetic, quoting, inventory and updating beliefs aloud. |

## Transfer checks grounded in public work

- [Alphalens](https://github.com/quantopian/alphalens/blob/master/alphalens/utils.py) aligns factors with forward returns and forms quantiles. Grouped rank supports a signal screen. Dense ranks are not equal-count portfolios. Keep forward outcomes out of feature windows. Test duplicates, stale panels and attrition.
- [Flint](https://www.twosigma.com/articles/introducing-flint-a-time-series-library-for-apache-spark/) motivates time windows and directional matching. Use last available release with tolerance for macro features. A later correction cannot be backfilled into an earlier decision. Verify session boundaries, source time zones and event overlaps. See also [QuantStart](https://www.quantstart.com/articles/Successful-Backtesting-of-Algorithmic-Trading-Strategies-Part-I/) for bias checks.
- [Empyrical](https://github.com/quantopian/empyrical/blob/master/empyrical/stats.py) motivates compounding and peak-relative losses. Sum log returns only in the valid domain. Separate an absolute peak-to-trough difference from relative drawdown. [Cvxportfolio](https://www.cvxportfolio.com/en/master/forecasts.html) motivates historical moments. Rolling sums are a prerequisite. Covariance needs centering, missing-data policy and stable arithmetic, correlation also needs valid scales.
- Exposure aggregation uses aligned weights and sensitivities. Attribution requires a benchmark and a defined decomposition. Rebalancing needs constraints, costs and holdings. A hindsight stock DP supplies none of those. For streaming order books distinguish sequence gaps, cancellations and venue rules from an append-only heap. Compare a simulated execution against a declared arrival price and volume benchmark.
- Scenario sampling requires a justified law. Check a weighted sampler against exact integer mass. Compare a transition recurrence with independent replications and Monte Carlo standard errors. Shuffling individual returns assumes exchangeability and can destroy volatility dependence. Use block methods when appropriate.

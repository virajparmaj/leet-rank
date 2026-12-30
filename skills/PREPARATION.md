# Ranking the local catalog

Run the shared command once from the repository root. It writes both full rankings to `reports/catalog/` and validates the exported files. The two skill directories share code and review data under `skills/`. Keep them together. Python 3.11+ needs no network, API key or third-party package for ranking.

```sh
python3 skills/rank_catalog.py
# Example rerun with both mixes changed, keeping the default lists intact
.venv/bin/python skills/rank_catalog.py --out reports/custom --fintech-mix fraud=75,underwriting=15,monitoring=10 --quant-mix investment=75,portfolio=15,quant=10
```

Use `--out DIR` for a separate run directory. Repeating a command there reuses its cache. Rerun the shared command without options to restore the configured defaults. The supplied snapshot has 4,143 IDs. The runner checks that count and matches each CSV to the actual ID set. Run `.venv/bin/leet-rank-validate` to verify the snapshot against its original pages.

| Output | How to use it |
|---|---|
| [Fintech Rank](../reports/catalog/fintech.md) and [Quant Rank](../reports/catalog/quant.md) | Practice order and top 50 with direct problem links. |
| `fintech.csv` and `quant.csv` | One ordered row per ID. Profile columns contain direct ratings, `direct` is their active average, `foundations` and `learning` are shared. `score` is on a 0–100 scale. Check `status`, `confidence`, and `basis` before interpreting small differences. |
| `assessments.jsonl` and `cache.json` | One assessment per problem for both pools and a source hash manifest. Reviewed rows contain a method, skill labels and transfer reasons. Provisional rows contain cohort support counts and no asserted skills. |
| `fintech_practice.json` and `quant_practice.json` | Read `trace` in order. Each pick includes its catalog rank, score, planning gain, unmet targets it helped fill, explanation and link. Read `goals`, `coverage`, `blocked` and `separate_drills` together. |
| `review_queue.csv` | Provisional IDs ordered by potential to displace a practice selection. A review requires permitted task evidence. |
| `validation.json` | Counts, exact ID matches, effective weights, profile mixes, coverage and file hashes. |

## Choose the work before choosing the weights

Identify what action follows the analysis, information available when it happens, feedback horizon, cost of an error and deliverable. A plain description is sufficient. A job posting can resolve ambiguity but earns no points. Include an analyst when their work informs the decision. Exclude generic product, reporting and engineering work without such a link.

- [Applied ML](fintech-rank/references/rubric.md) covers authorization decisions, credit origination and loan monitoring. A lender's “portfolio analyst” predicting arrears belongs here.
- [Investing](quant-rank/references/rubric.md) covers issuer research, portfolio analysis and market risk, and quantitative research. A credit analyst pricing a bond against peers belongs here.
- For mixed cases state the split in work. For example, someone spending three days modeling borrower default and two testing a bond spread signal gets a suggested 60/40 study-time split across the underwriting and quant views. Keep both rankings distinct. Within one pool choose percentages by expected task emphasis, disclose assumptions and use the defaults when no emphasis is given. Never infer the split from a title.

## Editable rubric

These are **expert judgments** for a statistics MS familiar with Python, SQL, pandas, ML and forecasting who is returning to algorithms. The learner benefits from invariant reasoning, timing and boundary handling. Basic syntax adds little. Change `weights`, `mix`, and `catalog_practice` independently in the [fintech config](fintech-rank/config/rubric.json) or [quant config](quant-rank/references/profiles.json). Supply every key and nonnegative whole percentages totaling 100 for each weight vector. Zero is allowed. Use `--view` for a single profile or `--mix` for the invoking skill. The shared command accepts pool-prefixed flags.

| Component | Rationale | Low 0 | Medium 2 | High 4 |
|---|---|---|---|---|
| Direct relevance 50% | The decision should determine the largest share. Rate separately for each profile. | #188's hindsight optimum cannot test a tradable forecast. | #121's running low can be inverted for an absolute loss measure, with substantial changes for relative drawdown. | #933 expires events at an inclusive authorization cutoff. #184 keeps all peer leaders including ties. |
| Transferable foundations 30% | Preserve useful techniques across decisions even when the story is artificial. | A literal answer with no reusable operation. | #70 practices a small recurrence. | #981's predecessor invariant supports release-time joins across multiple domains. |
| Learning value 20% | Reward what this learner would still have to derive, explain or debug. | #2878 reads a familiar table shape. | #2890 requires correctly preserving identifiers while reshaping. | #528 requires proving exact ticket probabilities and checking both CDF boundaries. |

Use 1 for a weak prerequisite or a familiar step, 3 for close adaptation, broad reuse or a consequential boundary choice. Credit only what the selected method exercises. The direct rating refers to a work operation. Even 4 can leave the larger decision untested. Use the method's reusable structure to justify foundations, and the learner's remaining challenge to justify learning.

For profile p, score = (50 × direct[p] + 30 × foundations + 20 × learning) / 4 at default weights. Overall is the profile percentage-weighted mean, rounded to four decimals. For #981, fintech direct is 0.40 × 3 + 0.35 × 4 + 0.25 × 4 = 3.6. With foundations and learning both 4 the score is 95. Sort descending, then shorter reviewed minutes, then numeric ID. Unknown minutes sort last on a tie. Many provisional rows share scores. Tie order carries no evidence of a meaningful difference.

Confidence describes task and method evidence. High means the central operation has a local implementation check, medium a statement-backed derivation and low a metadata prior. A check only covers tests run. Transfer judgments remain subjective at every confidence level. Neither confidence, difficulty, title, access flags, popularity, employer, interview reports nor mastery enters the score. No interview occurrence or hiring probability is implied.

## What the cache knows

The [catalog runner](rank_catalog.py) merges 112 applied reviews with 74 supported investment reviews, including 65 shared IDs. It validates input and method hashes and requires common learning, foundation and skill annotations to agree. For overlap it uses the applied method unless a checked quant implementation is available. Numerical fields from earlier interview rubrics are ignored. [Additional transfer judgments](cross_pool.psv) cover the other pool for 56 single-pilot IDs. The union is 121 statement-backed tasks. [Method checks](check_methods.py) target selected sampling, reporting, time availability and histogram boundaries.

For the other 4,022 rows the score is explicitly **provisional**. For each topic represented in the reviewed pilot, estimate each component from the reviewed group using (sum of ratings + 5 × 2) / (group size + 5). Average over distinct supported topics, rounding to six decimals. Fall back to 2 on all components when none has support. The five neutral examples are a judgment call to temper tiny groups. This provides a rough cohort prior only. Tags cannot establish the actual problem, solution or skill. Identical cohorts can tie across hundreds of rows. Pilot selection is purposive and these estimates have no out-of-sample calibration.

The source manifest covers the catalog, reviews, judgments and implementation. A change rebuilds the local cache. Weight or practice changes alone reuse it. Scores and plans always recompute. To deepen coverage, inspect the most influential provisional candidates first. The queue tests a one-point increase in direct and learning, capped at 4, against the smallest planning gain among picks after targets were filled. It uses the larger positive margin across pools and favors distinct cohorts on ties. This sensitivity scenario ignores unknown duplication and prerequisites. It estimates review priority only. For insufficient evidence keep the provisional row.

Read a supplied or authorized statement, constraints and method before promoting an ID. Use the relevant skill's scoped queue. Preserve input hashes. Add its reviewed record and judgment to the local review inputs, plus a reason and direct ratings for the other pool in `cross_pool.psv` if only one pilot covers it. For a second independent card, remove the corresponding cross-pool line. Keep shared ratings consistent. Rerun and inspect changed selections. Never write to the verified master or infer content from a title, tag or solution flag. Get approval before paid calls.

## Allocation

The default practice set has 25 places. Require at least five easy, twelve medium and two hard problems to combine fluency, sustained implementation and proof work. Leave six flexible. Both pools need five SQL, four temporal and two sampling tasks. Applied ML adds two rate and four state exercises. Investing adds three ranking and three aggregation exercises. Each active profile needs two problems with a **unique** highest direct rating of at least 3. Skills can overlap. A tied generalist satisfies no specialist minimum. `practice` holds separate small pilot goals.

Only reviewed problems count. Honor prerequisite IDs and exclude mastery ≥0.85. Explicit mastery in [0,1] overrides history. Otherwise a solved problem earns 0.8 × min(1, estimated / actual minutes) / (1 + 0.25 × failures). Unknown or unsolved starts at zero for planning. Completed problems seed familiarity and satisfy prerequisites.

At each step consider available problems first by number of open goals served. Break ties with active score × (1 − mastery) / (1 + 0.25 × prior family count + 2 × prior cluster count). When a problem is the final missing prerequisite for another and two slots remain, use the better of its own gain and their average gain. Then use ranking order. This greedy policy rewards coverage without editing scores. It cannot guarantee a global optimum. Report missing slots and each unmet minimum, including infeasible requests. Return the separate drills even when all coding goals pass.

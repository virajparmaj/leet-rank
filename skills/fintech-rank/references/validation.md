# Applied ML validation

The [full audit and cross-pool comparison](../../VALIDATION.md) covers the default run. The [pilot scorecard](../sample/scores.csv) is restricted to 112 statement reviews. Run `.venv/bin/python skills/fintech-rank/scripts/validate.py` to rebuild it in `reports/pilots/fintech/sample.csv`. The first ten cover five SQL tasks, four temporal tasks, one sampling task, one rate and five state tasks. All pilot minima pass. [Method tests](../tests/test_methods.py) check selected implementations against small fixtures. Timing and direct ratings remain expert judgments.

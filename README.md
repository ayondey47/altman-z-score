# Altman Z-Score

[![tests](https://github.com/ayondey47/altman-z-score/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/altman-z-score/actions/workflows/tests.yml)

Edward Altman's **Z-Score** — a classic bankruptcy / financial-distress predictor
that weights five financial ratios into a single score and maps it to a **safe**,
**grey**, or **distress** zone.

Three published variants are supported:

| Model | Use for | Equity input | Safe / Distress |
|-------|---------|--------------|-----------------|
| `original` | Public manufacturers | Market value | ≥ 2.99 / < 1.81 |
| `private` (Z') | Private firms | Book value | ≥ 2.90 / < 1.23 |
| `emerging` (Z'') | Non-manufacturers / EM (drops asset turnover) | Book value | ≥ 2.60 / < 1.10 |

The five ratios: X1 working capital/assets, X2 retained earnings/assets,
X3 EBIT/assets, X4 equity/liabilities, X5 sales/assets.

## Use it

```bash
python cli.py --demo
python cli.py --json sample_data/firm.json --model private
```

```python
from altman import Financials, compute_z

f = Financials(working_capital=400, retained_earnings=600, ebit=300,
               total_assets=2000, total_liabilities=700, sales=2400,
               market_value_equity=1800, book_value_equity=1300)

res = compute_z(f, "original")
print(res.z_score, res.zone)     # e.g. 3.41 'safe'
print(res.components)            # weighted contribution of each ratio
```

## Tests

```bash
pytest -q
```

Covers the original formula against a manual recomputation, safe/grey/distress
classification, all three model variants, the emerging model dropping X5, the
private model using book equity, and a leverage monotonicity check. Python
3.10 / 3.11 / 3.12. Stdlib only.

---

*Part of a finance/credit-risk portfolio by [Ayon Dey](https://github.com/ayondey47).
MIT licensed.*

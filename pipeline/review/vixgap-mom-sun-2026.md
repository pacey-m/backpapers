# Risk-Managed Stock Momentum with a VIX Volatility-Gap Cut (`vixgap-mom-sun-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Predicting Momentum Crashes: Option-Implied Risk, Market States, and Explainable Machine Learning for Dynamic Risk Management (孫浩陽, 2026). https://doi.org/10.56028/aemr.18.1.886-897.2026
- Found by: openalex (`doi:10.56028/aemr.18.1.886-897.2026#risk-managed-futures-momentum-with-vix-gap-cut`); text used: open-access PDF (https://madison-academic.com/index.php/aemr/article/download/189/189), read in memory, references and proofs removed (3,616 characters)
- One of several strategies in this paper: Risk-managed futures momentum with VIX gap cut: Cross-sectional 12-1 month momentum across equity-index, Treasury, energy, metal, grain, livestock and currency futures (long the top third, short the bottom third), rebalanced monthly. Exposure is scaled to a volatility target using 21-day momentum volatility and halved when the VIX minus S&P 500 realized volatility is unusually high.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The volatility-targeting plus VIX-gap rule needs only daily closes, so it can be tested on a long-short momentum portfolio of S&P 500 stocks, with ^VIX and ^GSPC as signals. Futures cannot be combined with these index signals in one universe, and equity momentum is also closer to what the paper studies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.712, annual return: 0.0705, annual vol: 0.1034
- Where: Table 3, p. 894, strategy S3 (gap + volatility targeting): developed-market equity momentum, Oct 2005 to Jun 2026, net of 10 bp per unit of position change, 1.5x cap. It is not an S&P 500 portfolio.

## Notes from extraction to coding
^VIX and ^GSPC are signal-only: exclude them from the ranking and always give them weight 0. Compute the gap on sessions where both have values, and use the latest available value if one is missing on the decision date. The current month-end is the decision date; if m0 is the current month-end, score = P(m-1) / P(m-12) - 1. Break ties in the ranking by ticker order. A stock needs non-missing prices at both score month-ends and for the 22 closes behind the 21 returns; do not forward-fill over missing prices. Only rank the columns that are members on the decision date. If momentum volatility is zero or not finite, hold nothing. Use the np.percentile default (linear) interpolation. The history window is about 700 sessions, which covers the 13 month-ends and the 504 + 21 sessions needed for the gap; stock prices start in 2016, while the gap uses only the two index series.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vixgap-mom-sun-2026 --match yes` (or `--match no --note "..."`)

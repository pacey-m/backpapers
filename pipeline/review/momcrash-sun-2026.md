# Volatility-Targeted Stock Momentum with an Implied-Realized Volatility Gap Cut (`momcrash-sun-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Predicting Momentum Crashes: Option-Implied Risk, Market States, and Explainable Machine Learning for Dynamic Risk Management (孫浩陽, 2026). https://doi.org/10.56028/aemr.18.1.886-897.2026
- Found by: openalex (`doi:10.56028/aemr.18.1.886-897.2026`); text used: open-access PDF (https://madison-academic.com/index.php/aemr/article/download/189/189), read in memory, references and proofs removed (3,616 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's volatility-targeted momentum with a volatility-gap cut (its S3 rule) needs only stock prices, the S&P 500 and the VIX. Its crash-probability models need a much longer training history than the engine supplies, so they are left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.712, annual return: 0.0705, annual vol: 0.1034
- Where: Table 3, strategy S3 (Gap + volatility targeting): developed-market momentum factor, 249 out-of-sample months from October 2005 to June 2026, net of 10 bp per unit of position change, 1.5x exposure cap.

## Notes from extraction to coding
Exclude ^GSPC and ^VIX from the stock ranking. Take the stock universe as the members on the decision date, and use the same columns for the previous formation month-end(s). The 21-day momentum window can reach back across one or two month-ends, so form groups at each needed month-end. A formation at month-end f needs month-end closes f-12 and f-1. In daily returns, skip NaN stocks when averaging and do not forward-fill across missing prices. Compute index and stock returns on sessions where the value exists. Align ^VIX to the session index, forward-filling at most a few days. Use sample standard deviation (ddof=1). If momentum volatility cannot be computed or is zero, return zero weights. If fewer than 252 gap observations exist, apply no cut.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momcrash-sun-2026 --match yes` (or `--match no --note "..."`)

# Low-Beta Treasury Futures Spread (2-Year vs 30-Year) (`lowbeta-treasury-curve-koijen-2023`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Understanding the Ownership Structure of Corporate Bonds (Ralph S. J. Koijen, Motohiro Yogo, 2023). https://doi.org/10.1257/aeri.20210550
- Found by: openalex (`doi:10.1257/aeri.20210550#low-beta-treasury-futures-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Low-beta Treasury futures spread: Apply the same leveraged low-beta idea along the US yield curve with futures: long 2-year T-note (ZT=F) and short 30-year T-bond (ZB=F), each sized inversely to its beta to an equal-weight Treasury futures basket, gross exposure capped at 200%, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested low-beta spread along the Treasury curve needs only daily futures returns. It is a distinct, hedged, rates-only test of the paper's leveraged low-beta idea, built from the abstract with our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns with pct_change without forward-filling, drop rows with any NaN among the four, then take the last 252 rows. Use the same ddof for covariance and variance. Return weights for all four tickers, with ZF=F and ZN=F at 0. With the floor and the cap, the weights are w_ZT = k / b_ZT and w_ZB = -k / b_ZB, where k = min(1, 2 / (1/b_ZT + 1/b_ZB)).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lowbeta-treasury-curve-koijen-2023 --match yes` (or `--match no --note "..."`)

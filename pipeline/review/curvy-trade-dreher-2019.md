# Curvy Trade: G10 Currencies Sorted on Relative Yield-Curve Curvature (`curvy-trade-dreher-2019`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: From carry trades to curvy trades (Ferdinand Dreher, Johannes Gräb, Thomas Kostka, 2019). https://doi.org/10.1111/twec.12877
- Found by: openalex (`doi:10.1111/twec.12877#curvy-trade-relative-curvature-sort`); text used: full text (https://pure.rug.nl/ws/files/59906918/QBAR18029ENN.en.pdf), read in memory, references and proofs removed (6,069 characters)
- One of several strategies in this paper: Curvy trade (relative curvature sort): Monthly, rank the G10 currencies on their Nelson-Siegel yield-curve curvature minus the US curvature, buy the highest and sell the lowest (one to four per side). It needs zero-coupon yields from three months to ten years for each country.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The curvy trade ranks G10 currencies on a curvature factor fitted to each country's zero-coupon yield curve from three months to ten years. The engine has no non-US yield curves, only short-rate differences between currencies, so the signal cannot be computed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.39, annual return: 0.0264, annual vol: 0.067
- Where: Table 3 of the ECB Working Paper 2149 version, 'Curvature' sort, k = 3 (three long, three short), 1991-2015, net of transaction costs with full monthly turnover. The same table gives Sharpe ratios of 0.56 (k = 1), 0.36 (k = 2) and 0.36 (k = 4).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review curvy-trade-dreher-2019 --match yes` (or `--match no --note "..."`)

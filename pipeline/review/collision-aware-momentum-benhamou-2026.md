# Collision-Aware Cross-Asset ETF Momentum (Common-Mode Penalty) (`collision-aware-momentum-benhamou-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Penalize the Common Trade: A Collision-Aware Layer for Learned Portfolios (Eric Benhamou, Jean-Jacques Ohana, Beatrice Guez, Ethan Setrouk, Chamyl Saadi, Thomas Jacquot, 2026). https://arxiv.org/abs/2611.03453
- Found by: arxiv (`arxiv:2611.03453`); text used: arXiv HTML (https://arxiv.org/html/2611.03453)
- Model: claude-opus-5-5
- Decision: replicate. The tested rule is fully specified and uses only weekly adjusted closes of ten liquid US-listed ETFs that all have prices from before 2016. The rule ranks 52-week momentum minus a penalty on each ETF's absolute loading on the leading principal component of 104-week weekly returns, then holds the top three.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.667, annual return: 0.0798, annual vol: 0.1068
- Where: Table 4 (and Table 6, phi=0.75 row), collision-aware rule with phi=0.75, 760 weeks Jan 2012 - Jul 2026, 10 bp per dollar traded. Sharpe is in excess of SHY; the annual return is CAGR.

## Notes from extraction to coding
Weekly price series: group the daily history by calendar week (for example ISO year-week, or resample 'W-FRI' taking the last available close). Keep the current week only because the decision date is that week's last session. Use up to 105 weekly prices, giving 104 returns, for the covariance and 53 weekly prices for momentum. Require at least 105 weekly prices for all tickers; before that, return an empty or zero-weight portfolio. If the cross-sectional std of either vector is zero, set that z-vector to zeros. The eigenvector sign does not matter because absolute values are used; take numpy.linalg.eigh and use the column with the largest eigenvalue. When ranking, sort by score descending with a stable sort over the original universe order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review collision-aware-momentum-benhamou-2026 --match yes` (or `--match no --note "..."`)

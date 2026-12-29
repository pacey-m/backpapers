# Implied-Volatility Distance and Delta-Neutral Call-Writing Returns (`vol-distance-options-yuan-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Volatility Adjustment and Equity Option Return Predictability (Jialei Yuan, Dehong Liu, Lu Zhou, Carl Chen, Yukun Shi, 2026). https://doi.org/10.66977/xsci.2611.006q
- Found by: openalex (`doi:10.66977/xsci.2611.006q`); text used: full text (https://xsci.com/preprint/doi/10.66977/xsci.2611.006q.pdf), read in memory, references and proofs removed (11,628 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is built from each stock's daily 30-day at-the-money implied volatility, and the positions are individual equity calls hedged with shares. Our data holds no options or implied volatility for individual stocks, and a price-based substitute would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vol-distance-options-yuan-2026 --match yes` (or `--match no --note "..."`)

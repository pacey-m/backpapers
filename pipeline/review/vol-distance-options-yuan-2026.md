# Implied-Volatility Distance and Delta-Neutral Call-Writing Returns (`vol-distance-options-yuan-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Volatility Adjustment and Equity Option Return Predictability (Jialei Yuan, Dehong Liu, Lu Zhou, Carl Chen, Yukun Shi, 2026). https://doi.org/10.66977/xsci.2611.006q
- Found by: openalex (`doi:10.66977/xsci.2611.006q`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy sorts individual US stocks by the recent path of their 30-day at-the-money implied volatility and trades delta-neutral written call positions. Both the signal (option-implied volatility per stock) and the traded instruments (equity options) need option data that free daily price series cannot provide.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vol-distance-options-yuan-2026 --match yes` (or `--match no --note "..."`)

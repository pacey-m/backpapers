# Low Share Price Effect (`price-blume-1973`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: PRICE, BETA, AND EXCHANGE LISTING (Marshall E. Blume, Frank Husic, 1973). https://doi.org/10.1111/j.1540-6261.1973.tb01772.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1973.tb01772.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the nominal share price at each past date, but the only prices available are adjusted for later splits and dividends. Ranking on adjusted levels would build look-ahead bias into the backtest, so it is not a usable proxy.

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
      `python -m pipeline review price-blume-1973 --match yes` (or `--match no --note "..."`)

# Momentum, Low-Volatility and Reversal-Value Composite Long-Short (S&P 500) (`factor-composite-ls-blitz-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Factor Investing Revisited (David C. Blitz, 2015). https://doi.org/10.3905/jii.2015.6.2.007
- Found by: openalex (`doi:10.3905/jii.2015.6.2.007`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes an equal allocation to the value, momentum and low-volatility factors. A price-only long-short version on point-in-time S&P 500 members can be built, using long-term reversal as the value proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Percentile ranks computed per signal over stocks with all three signals available. Prices are adjusted closes; a window of about 500 sessions is available, and the V signal needs 480 sessions of history plus the current day. Skip the rebalance (hold no change or flat) if fewer than 50 eligible stocks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-composite-ls-blitz-2015 --match yes` (or `--match no --note "..."`)

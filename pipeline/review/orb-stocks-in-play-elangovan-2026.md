# Opening-Range Breakout on High-Relative-Volume Names (Stocks in Play) (`orb-stocks-in-play-elangovan-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: The Opening-Range Breakout on Stocks in Play: The Edge Is Real, the Profits Are Not (Shanmugam Elangovan, 2026). https://doi.org/10.5281/zenodo.25454711
- Found by: openalex (`doi:10.5281/zenodo.25454711`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the Zarattini-Barbon-Aziz 5-minute opening-range breakout on high-relative-volume stocks, which can be implemented with the engine's intraday stock/ETF bars including volume. The paper's own finding is that spreads remove the edge, so this is a re-test of that claim.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Relative volume uses the first 5-minute bar volume of each of the prior 14 sessions; skip instruments with insufficient history. ATR(14) is computed from daily OHLC aggregated from the intraday bars. Entry fills one minute after the 09:35 decision. Record entry price and stop level per position for later stop checks. Return flat weights at close-1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review orb-stocks-in-play-elangovan-2026 --match yes` (or `--match no --note "..."`)

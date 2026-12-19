# QQQ Buy-and-Hold plus Selective TQQQ 5-Minute Opening-Range Breakout (`qqq-hold-tqqq-orb-aziz-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Invested All Day, Trading All Morning Combining QQQ buy-and-Hold with Intraday TQQQ Opening-range Trading (Andrew Aziz, Carlo Zarattini, 2026). https://doi.org/10.2139/ssrn.7778440
- Found by: ssrn (`doi:10.2139/ssrn.7778440`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a complete, implementable rule: hold QQQ all the time and add a filtered 5-minute opening-range breakout in TQQQ, with the filters on volume, VWAP and candle body. The engine's intraday mode supports it; only stop and sizing details are filled in by assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.44, annual return: None, annual vol: None
- Where: Abstract: Sharpe 1.44 and 29.4% max drawdown for the selective version (QQQ hold plus filtered TQQQ ORB), January 2016 to November 2026.

## Notes from extraction to coding
The first 5-minute bar is 09:30-09:35, so the 09:35 decision can use that completed bar. Skip days with missing bars. Needs 20 prior sessions of first-bar volume and 14 daily bars for ATR before trading. Always return QQQ=1.0 in every target; return the TQQQ weight as 0 when flat. Track the TQQQ entry price from the position's entry data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review qqq-hold-tqqq-orb-aziz-2026 --match yes` (or `--match no --note "..."`)

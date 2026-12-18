# Same-Calendar-Month Stock Return Seasonality (Long-Short) (`same-month-seasonality-keloharju-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Return Seasonalities (Matti Keloharju, Juhani T. Linnainmaa, Peter Mikael Nyberg, 2016). https://doi.org/10.1111/jofi.12398
- Found by: openalex (`doi:10.1111/jofi.12398`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core strategy (rank stocks by their average return in the same calendar month in past years, go long top and short bottom) needs only daily prices, so it can be tested on the point-in-time S&P 500 universe. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes: take the last session of each calendar month. Return for month k = close at end of k / close at end of previous month - 1. If a stock lacks data for the required month, skip that observation. If fewer than 20 stocks have a signal, hold no positions. With the ~500 session window, use whichever past same-month observations exist (1 or 2).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review same-month-seasonality-keloharju-2016 --match yes` (or `--match no --note "..."`)

# Lo-MacKinlay Cross-Sectional Contrarian on Large Cryptocurrencies (`lomackinlay-crypto-contrarian-chowdhury-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Momentum and Contrarian Returns in Cryptocurrency Investments (Shah Saeed Hassan Chowdhury, Rashida Sharmin, 2026). https://doi.org/10.26710/jafee.v12i4.4193
- Found by: openalex (`doi:10.26710/jafee.v12i4.4193`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes Lo-MacKinlay style contrarian and momentum portfolios on 19 large cryptocurrencies, which can be built from daily crypto closes. Details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decision on UTC calendar days; use a 7-day lookback. Skip coins with NaN prices. If fewer than 5 coins are available, hold zero. Weights sum to about 0 and gross is 1.0. The backtest starts when enough coins have history; coins listed from 2017-11-09 fit the 7-day lookback.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lomackinlay-crypto-contrarian-chowdhury-2026 --match yes` (or `--match no --note "..."`)

# Liquid Betting Against Beta in Large-Cap Stocks (`liquid-bab-sp500-auer-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Liquid Betting against Beta in Dow Jones Industrial Average Stocks (Benjamin Rainer Auer, Frank Schuhmacher, 2015). https://doi.org/10.2469/faj.v71.n6.4
- Found by: openalex (`doi:10.2469/faj.v71.n6.4`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a betting-against-beta long-short strategy on liquid large-cap stocks, which is computable from daily prices. It is tested on point-in-time S&P 500 members instead of the 30 Dow stocks, with unstated details filled by the standard Frazzini-Pedersen choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing data in the 252-session window. Use only data up to and including the decision date. Beta uses SPY returns aligned by date. If either leg is empty, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review liquid-bab-sp500-auer-2015 --match yes` (or `--match no --note "..."`)

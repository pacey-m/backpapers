# Price vs 50-Day Moving Average with 1% Band, Applied to Each Stock (`ma-filter-stocks-masry-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: The Impact of Technical Analysis on Stock Returns in an Emerging Capital Markets (ECM’s) Country: Theoretical and Empirical Study (Mohamed Masry, 2017). https://doi.org/10.5539/ijef.v9n3p91
- Found by: openalex (`doi:10.5539/ijef.v9n3p91`); text used: open-access PDF (http://www.ccsenet.org/journal/index.php/ijef/article/download/65493/35952), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core rule is a simple moving-average crossover (1-day vs 50-day average, with a 1% filter band) applied per stock, which needs only daily closes. The Egyptian stocks are not available, so it is tested on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the hysteresis state per stock over the history window each day. Stocks with fewer than 50 observations are flat. Stocks that leave the index are dropped from the weights. Use 1/N with N equal to the number of current members that have price data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-filter-stocks-masry-2017 --match yes` (or `--match no --note "..."`)

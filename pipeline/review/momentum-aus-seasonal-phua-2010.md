# Price Momentum Winners-Minus-Losers (Australian Momentum Study Applied to S&P 500) (`momentum-aus-seasonal-phua-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The influence of time, seasonality and market state on momentum: insights from the Australian stock market (Victor Phua, Howard Chan, Robert W. Faff, Robert S. Hudson, 2010). https://doi.org/10.1080/09603107.2010.510463
- Found by: openalex (`doi:10.1080/09603107.2010.510463`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a price-based stock momentum strategy (winners vs losers) that can be tested on S&P 500 members with daily prices, with details filled in from standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision: rank by close[-22]/close[-148]-1 (21 and 147 sessions back from the latest close). Drop stocks with NaN in the window. Decile size = floor(n/10), at least 1. Long weights 0.7/N each, short -0.3/N each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-aus-seasonal-phua-2010 --match yes` (or `--match no --note "..."`)

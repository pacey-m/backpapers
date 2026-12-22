# Election-Cycle Seasonal Size Spread (IWM vs SPY) (`election-cycle-size-spread-waggle-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Is the “sell in May and go away” adage the result of an election-year effect? (Doug Waggle, Pankaj Agrrawal, 2018). https://doi.org/10.1108/mf-12-2017-0505
- Found by: openalex (`doi:10.1108/mf-12-2017-0505#election-year-size-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Election-year size spread: Monthly, long IWM and short SPY in November-April and the reverse in May-October of even years, capturing the size-portfolio differences the paper considers.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's election-year gating of the seasonal size effect can be built as a monthly IWM-minus-SPY spread using only daily ETF closes. It is distinct from the other entries, which hold the market itself.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision for the holding month H (the next calendar month). Use the year of H, not of the decision date: a December decision targets January of the next year, which flips parity. Hold the weights through the whole month; with M rebalancing, return the full target each month. All weights 0 in flat months. Both legs trade only at month-end switches.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review election-cycle-size-spread-waggle-2018 --match yes` (or `--match no --note "..."`)

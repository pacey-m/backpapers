# Cross-Sectional Return Seasonality at Monthly Rebalancing Lags (Weekly Long-Short) (`rebalancing-seasonality-weekly-ls-bogousslavsky-2016`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Infrequent Rebalancing, Return Autocorrelation, and Seasonality (Vincent Bogousslavsky, 2016). https://doi.org/10.1111/jofi.12436
- Found by: openalex (`doi:10.1111/jofi.12436`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract points to cross-sectional return seasonality, where a stock's returns at past multiples of the rebalancing horizon predict its future returns. I implemented this as a weekly long-short S&P 500 strategy using returns at 4-week lag multiples, which uses prices only. Everything in the signal specification is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use about 21 weeks of history. Weekly return = last-session close over the previous week's last-session close. Drop NaN stocks. Decile size = max(1, floor(n*0.1)).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rebalancing-seasonality-weekly-ls-bogousslavsky-2016 --match yes` (or `--match no --note "..."`)

# 200-Day Moving Average Timing on Energy Futures (`ma-timing-energy-futures-chang-2018`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Moving Average Market Timing in European Energy Markets: Production Versus Emissions (Chia‐Lin Chang, Jukka Ilomäki, Hannu Laurila, Michael J. McAleer, 2018). https://doi.org/10.3390/en11123281
- Found by: openalex (`doi:10.3390/en11123281`); text used: open-access PDF (https://www.mdpi.com/1996-1073/11/12/3281/pdf?version=1543131450), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's moving-average market timing rule can be computed from daily prices. Brent is available as a CME/ICE-style futures series, and carbon and coal futures are replaced by the energy futures in the engine's list, which I flag as deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.07, annual return: 0.025, annual vol: 0.198
- Where: Table A1 and Table A8, Brent Oil, MA200 daily rule (annualised return before dividends 0.025, volatility 0.198). The Sharpe ratio of 0.07 is the row average over MA40-MA200 in Table A1.

## Notes from extraction to coding
Use closes up to and including the decision date for the 200-day SMA and the comparison. Hold 0 weight when fewer than 200 closes are available. Weights are 0.2 or 0 per market. Futures prices are back-adjusted, so use only ratios and averages of the adjusted closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-timing-energy-futures-chang-2018 --match yes` (or `--match no --note "..."`)

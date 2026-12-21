# 10-Month Moving-Average Trend Filter on US Equities (Sequence Risk Engine) (`trend-10m-sma-sequence-risk-clare-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Reducing Sequence Risk Using Trend Following and the CAPE Ratio (Andrew Clare, James Seaton, Peter N. Smith, Stephen Thomas, 2017). https://doi.org/10.2469/faj.v73.n4.5
- Found by: openalex (`doi:10.2469/faj.v73.n4.5`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/17447/1/Reducing%20sequence%20risk%20-%20FINAL.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's risk engine is a 10-month moving-average trend filter on the S&P 500 that switches between equities and cash, which can be computed from daily ETF closes. The withdrawal-rate and CAPE analysis is not a trading rule, so only the trend filter is tested.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.0884, annual vol: 0.0986
- Where: Table 2 Panel B, S&P with trend following: annualised real return 8.84%, real volatility 9.86%, 1872-2014. Buy-and-hold: 6.82% and 14.29%.

## Notes from extraction to coding
Resample the daily closes to the last session of each month. SMA = mean of the last 10 month-end closes including the current one. Return weight 1.0 if the close is above the SMA, else 0.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trend-10m-sma-sequence-risk-clare-2017 --match yes` (or `--match no --note "..."`)

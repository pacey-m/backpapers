# Bitcoin Intraday Momentum: Opening Window Predicts the Last Half-Hour (`btc-intraday-tsmom-shen-2021`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Bitcoin intraday time series momentum (Dehua Shen, Andrew Urquhart, Pengfei Wang, 2021). https://doi.org/10.1111/fire.12290
- Found by: openalex (`doi:10.1111/fire.12290`); text used: open-access PDF (https://centaur.reading.ac.uk/100181/3/21Sep2021Bitcoin%20Intraday%20Time-Series%20Momentum.R2.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's timing rule (first-period return predicts the last half-hour return) can be run on Coinbase 1-minute BTC-USD bars with UTC decision times. The 5pm-EST close and the volume-spike open map to fixed clock times.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.653, annual return: 0.07817, annual vol: 0.11976
- Where: Table 5, full sample, timing rule eta(r_ONFH), gross of costs, pooled five exchanges, 2013-2020.

## Notes from extraction to coding
Decisions occur once a day at 16:30 New York to enter and 'close-1' (16:59 NY) to exit. The signal needs prices at 17:00 NY the previous day and at 09:40 NY today; compute these from the minute history. Convert New York times to UTC per date with DST (21:00 UTC in EDT, 22:00 UTC in EST). Skip a day if any needed bar is missing. Long when r_ONFH > 0, otherwise short.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-intraday-tsmom-shen-2021 --match yes` (or `--match no --note "..."`)

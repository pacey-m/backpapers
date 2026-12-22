# Intraday Momentum on Crypto Abnormal-Return Days (`abnormal-day-momentum-crypto-caporale-2020`)

- Outcome: **failed** on 2026-12-22 (AI-generated, unverified)
- Paper: Momentum effects in the cryptocurrency market after one-day abnormal returns (Guglielmo Maria Caporale, Alex Plastun, 2020). https://doi.org/10.1007/s11408-020-00357-1
- Found by: openalex (`doi:10.1007/s11408-020-00357-1`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11408-020-00357-1.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's Strategy 1 (trade in the direction of an abnormal daily move once it is detected intraday, then close at day end) can be tested with 1-minute Coinbase bars for BTC, ETH and LTC. Missing details such as the baseline window and detection hour are filled with standard choices and listed as deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
A day is a UTC calendar day, with the open being the 00:00 price. Use only completed days for m and s, and skip a coin on a day when fewer than 90 days of history are available. A coin triggers at most once per day (only the 14:00 decision can open positions). Flatten everything at close. The mean and standard deviation are of the percentage open-to-close daily returns.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 2280 60Min bars needs 1536 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review abnormal-day-momentum-crypto-caporale-2020 --match yes` (or `--match no --note "..."`)

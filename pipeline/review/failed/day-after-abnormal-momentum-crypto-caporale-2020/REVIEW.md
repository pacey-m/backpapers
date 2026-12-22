# Day-After Momentum Following Abnormal Daily Returns in BTC, ETH and LTC (`day-after-abnormal-momentum-crypto-caporale-2020`)

- Outcome: **failed** on 2026-12-22 (AI-generated, unverified)
- Paper: Momentum effects in the cryptocurrency market after one-day abnormal returns (Guglielmo Maria Caporale, Alex Plastun, 2020). https://doi.org/10.1007/s11408-020-00357-1
- Found by: openalex (`doi:10.1007/s11408-020-00357-1#day-after-abnormal-return-momentum-daily-crypto`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11408-020-00357-1.pdf), read in memory
- One of several strategies in this paper: Day-after abnormal-return momentum (daily crypto): Daily rebalance on BTC-USD, ETH-USD and LTC-USD. If the previous day's open-to-close return was beyond mean +/- k standard deviations (k=2 for BTC, 1.5 for ETH and LTC; 90-day window), take a one-day position in the same direction (the paper uses the opposite direction for BTC after up days and ETH after down days) and exit at the next day's close.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The day-after rule only needs daily returns of BTC, ETH and LTC. The engine's intraday mode fills one minute after a decision at the UTC close, which reproduces entering at the start of the next day and exiting at its close.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute daily returns from the 1-day bars (UTC day). The 90-day window excludes the signal day. A flat result is the default when the history is shorter than 91 days. Rebuild the targets at each daily close decision (no carry-over), so positions last one day. Per-coin weight is 1/3. In the signal table: BTC short on both abnormal-up and abnormal-down days; ETH long on both; LTC follows the sign of R.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 120 1Day bars needs 89 more bars before 2017-12-02 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review day-after-abnormal-momentum-crypto-caporale-2020 --match yes` (or `--match no --note "..."`)

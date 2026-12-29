# Time-Series Trend Following Across Futures Markets (`tsmom-futures-lalwani-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Beat the Drift, Not Zero: A Catalogue of Null Results for End-of-Day Trading Signals on the National Stock Exchange of India (Abhishek Lalwani, 2026). https://doi.org/10.5281/zenodo.25542745
- Found by: openalex (`doi:10.5281/zenodo.25542745#time-series-trend-following-across-futures`); text used: full text (https://zenodo.org/records/25542746/files/paper2_drift_benchmark_negative_results.pdf), read in memory, references and proofs removed (3,252 characters)
- One of several strategies in this paper: Time-series trend following across futures: The paper tests time-series trend following only on Indian indices; apply a standard sign-of-past-return rule, long or short, to equity index, Treasury, energy, metal, grain and currency futures (for example ES=F, ZN=F, CL=F, GC=F, ZC=F, 6E=F, 6J=F), rebalanced monthly. The lookback is not stated in the paper.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports a time-series trend-following family on Indian indices but states no signal formula, lookback or weighting. A standard 12-month sign rule on futures can be tested, as a low-confidence version in which those details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Table 1, row H-E); our own choice: The 16 futures markets; the paper uses Indian indices.
- Rule 2: our own choice: The 12-month lookback, month-end sampling and no skipped month.
- Rule 3: our own choice: The sign-of-past-return signal, long or short, and the flat case.
- Rule 4: our own choice: Equal notional weights without volatility scaling.
- Rule 5: found in the paper (Section 3, Protocol, item 1); our own choice: Execution at the next close instead of the next open, and monthly holding.

## Notes from extraction to coding
Take month-end closes as the last available close in each calendar month within the history passed in (resample by month and take the last value). The lookback needs 13 month-end values, with the current decision date as the latest. Returns are ratios of back-adjusted prices. If a market lacks 13 month-ends or has a missing value at either endpoint, give it weight 0. Do not redistribute its 1/16 slice to other markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tsmom-futures-lalwani-2026 --match yes` (or `--match no --note "..."`)

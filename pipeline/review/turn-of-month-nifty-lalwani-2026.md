# Turn-of-Month Timing on the NIFTY 50 (`turn-of-month-nifty-lalwani-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Beat the Drift, Not Zero: A Catalogue of Null Results for End-of-Day Trading Signals on the National Stock Exchange of India (Abhishek Lalwani, 2026). https://doi.org/10.5281/zenodo.25542745
- Found by: openalex (`doi:10.5281/zenodo.25542745#turn-of-month-on-equity-index-futures`); text used: full text (https://zenodo.org/records/25542746/files/paper2_drift_benchmark_negative_results.pdf), read in memory, references and proofs removed (3,252 characters)
- One of several strategies in this paper: Turn-of-month on equity index futures: Calendar rule from the paper's calendar family: hold ES=F, NQ=F and RTY=F long only around the turn of the month and stay flat otherwise, trading daily. The paper does not give the day window, so a standard one must be chosen.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's calendar family tests a turn-of-month rule on the NIFTY, which daily prices can reproduce through a NIFTY 50 ETF. The paper gives no day window, so that part is our standard choice, and the authors report no surviving turn-of-month effect.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Table 1, calendar row); our own choice: INDY as the NIFTY 50 proxy; long only at 100% of NAV
- Rule 2: our own choice: The whole window: last session of the month plus the first three of the next
- Rule 3: found in the paper (Section 3, Protocol, item 1); our own choice: The exact entry and exit sessions and the decision days
- Rule 4: our own choice: Cash outside the window and no filters or stops

## Notes from extraction to coding
The code must know how many NYSE sessions remain in the month without looking at future prices. Build the calendar deterministically, for example with pandas.tseries.holiday rules: weekdays minus New Year's Day, Martin Luther King Jr. Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with the NYSE weekend-observance rules. A Saturday New Year's Day is not observed on the preceding Friday. Also exclude the one-off closures 2018-12-05 and 2025-01-09. Count the position of the decision date within its month on this calendar. If it is the third-to-last session, return INDY = 1.0. If it is the second session of the month, return INDY = 0.0. Otherwise return no change. On the first decision, if the date falls inside the holding period, you may wait for the next entry signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review turn-of-month-nifty-lalwani-2026 --match yes` (or `--match no --note "..."`)

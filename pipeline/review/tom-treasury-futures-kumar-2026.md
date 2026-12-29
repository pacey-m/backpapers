# Turn of the Month in Treasury Futures (5-Year, 10-Year, 30-Year) (`tom-treasury-futures-kumar-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Backtest Validator: a test battery for killing false positives in trading-signal research (Naresh Kumar Parveen Kumar, 2026). https://doi.org/10.5281/zenodo.25536055
- Found by: openalex (`doi:10.5281/zenodo.25536055#turn-of-the-month-in-treasury-futures`); text used: full text (https://zenodo.org/records/25536056/files/backtest-validator-paper.pdf), read in memory, references and proofs removed (2,787 characters)
- One of several strategies in this paper: Turn of the month in Treasury futures: The paper's turn-of-the-month window (last session of the month and first three of the next) applied to Treasury futures ZF=F, ZN=F and ZB=F in equal weights, flat otherwise; daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's turn-of-the-month signal is kept unchanged and applied to Treasury futures as our own cross-asset extension, which the paper does not test. Moving it to SPY or ES would only duplicate the S&P 500 entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.3, A published anomaly: the turn of the month); our own choice: Applying the window to ZF=F, ZN=F and ZB=F; the paper tests stock indexes only
- Rule 2: found in the paper (Section 2.1, Data, timing and costs); our own choice: Deciding two sessions ahead to match the engine's next-close execution
- Rule 3: our own choice: Equal weights of one third per future, 100% total notional, long only
- Rule 4: found in the paper (Section 4.3, A published anomaly: the turn of the month); our own choice: Trading only on changes of state, and the expected time out of the market

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade ZF, ZN and ZB Treasury futures, but the paper has no bond or Treasury version of turn-of-the-month, as a side strategy or otherwise. It tests only US stock indexes, and Treasuries are not close substitutes. Trade the S&P 500 (SPY or ES futures) with the same window, or drop this entry. (the paper: "Index data only. Results are for three US indexes, mostly long-only timing")

## Notes from extraction to coding
The calendar position of session t+2 must not come from future price data. Build the NYSE calendar in code: weekdays minus the regular holidays (New Year's Day, MLK Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth from 2022, Independence Day, Labor Day, Thanksgiving, Christmas), with the usual weekend-observance rules. A Saturday New Year's Day is not observed on the preceding Friday. Compute Good Friday from the Easter algorithm. A known one-off closure such as a national day of mourning may be ignored. Return the target only when it differs from the current position state (held or not held); otherwise return no change. On the first call, this naturally gives the correct state, including when it falls inside a window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tom-treasury-futures-kumar-2026 --match yes` (or `--match no --note "..."`)

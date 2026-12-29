# Turn of the Month on the S&P 500 (Last Day plus First Three) (`turn-of-month-kumar-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Backtest Validator: a test battery for killing false positives in trading-signal research (Naresh Kumar Parveen Kumar, 2026). https://doi.org/10.5281/zenodo.25536055
- Found by: openalex (`doi:10.5281/zenodo.25536055#turn-of-the-month-on-the-s-p-500`); text used: full text (https://zenodo.org/records/25536056/files/backtest-validator-paper.pdf), read in memory, references and proofs removed (2,787 characters)
- One of several strategies in this paper: Turn of the month on the S&P 500: Long SPY only over the last trading day of each month and the first three of the next (the paper's tom1+3), otherwise cash; decided daily using the exchange calendar.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The turn-of-the-month rule (tom1+3) needs only the trading calendar and S&P 500 prices, which SPY provides. It is a calendar signal, distinct from the trend and volatility-target entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.3, A published anomaly: the turn of the month)
- Rule 2: found in the paper (Section 2.1, Data, timing and costs); our own choice: Deciding two sessions ahead to fit the engine's next-close fill, and using the regular holiday calendar.
- Rule 3: found in the paper (Section 2.1, Data, timing and costs); our own choice: A full 100% weight when invested; cash earns nothing in our engine.

## Notes from extraction to coding
Do not infer month ends from the price window, since future rows are not available. Build the NYSE session calendar from rules using only pandas and numpy. Exclude weekends, New Year's Day, Martin Luther King Jr. Day, Presidents' Day, Good Friday (compute Easter algorithmically), Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas.

Weekend holidays are observed on Friday if they fall on Saturday and on Monday if they fall on Sunday. The exception is New Year's Day on a Saturday, which is not observed on the preceding Friday. Half-days are normal sessions.

For past unscheduled closures (for example 2018-12-05 and 2025-01-09), do not add them to the forward-looking calendar.

Let d2 be the second calendar session strictly after the decision date t. Set the weight to 1 if d2 is the last session of its month or has ordinal 1 to 3 within its month, else 0. Return the target every day, or 'no change' when it equals the current position, so that no daily rebalancing trades occur.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review turn-of-month-kumar-2026 --match yes` (or `--match no --note "..."`)

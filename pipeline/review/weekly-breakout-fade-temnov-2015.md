# Weekly EUR/USD Breakout Fade with Trailing Stop (`weekly-breakout-fade-temnov-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Analysis of Ornstein-Uhlenbeck process stopped at maximum drawdown and application to trading strategies with trailing stops (Grigory Temnov, 2015). https://arxiv.org/abs/1507.01610
- Found by: arxiv (`arxiv:1507.01610`); text used: full text (https://arxiv.org/pdf/1507.01610), read in memory, references and proofs removed (336 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a weekly EUR/USD strategy that fades the first move from the week's starting level, with a trailing stop, a profit target and yearly re-fitted thresholds. It can be copied loosely with intraday bars of the euro ETF FXE, which holds the same currency.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, p. 4); our own choice: FXE as the instrument, 30-minute bars, decision times and the pip-to-dollar mapping
- Rule 2: found in the paper (Section 1, General idea of the strategy, p. 2); our own choice: previous week's close rather than the week's opening rate
- Rule 3: found in the paper (Section 1, strategy outline, p. 2); our own choice: at most one position per week
- Rule 4: found in the paper (Section 1, strategy outline, p. 2); our own choice: checks at decision times only; decision price taken as the entry price
- Rule 5: found in the paper (Section 1, strategy outline, p. 2); our own choice: decision one minute before the close
- Rule 6: found in the paper (Section 2, p. 4-5); our own choice: position size of 100% of NAV instead of the paper's leverage
- Rule 7: found in the paper (Section 2, p. 3); our own choice: search grid, price-return objective, zero for weeks without a trade

## Notes from extraction to coding
- Make the function stateless if possible. At each call, replay this week's decision-time prices (including the current one) through rules 3-4 with the year's parameters and return the resulting target (+1, -1 or 0).
- The price at a decision time is the close of the latest completed bar (the latest available price at close-1). Use the same sampling in the yearly optimisation, with the week's last decision price as the forced exit.
- Last session of the week: Friday, or Thursday when Friday is a NYSE holiday (Good Friday, observed Independence Day, Christmas, Juneteenth and similar). This calendar is known in advance, so compute it from the date and never from future bars. As a fallback, if a position from an earlier week is still open, close it at the first decision of the new week.
- Thresholds are absolute dollar differences (k pips = k * 0.01 USD). Compare with a small tolerance (1e-9).
- Request at least the whole previous calendar year of 30-minute bars plus the current week (about 530 sessions at most). 2017 bars give the 2018 parameters. Cache the parameters by year, computed only from bars dated in year N-1.
- A week belongs to the year of its last session in the estimation.
- Ties in the optimisation: take the first set in ascending (U, D, TS, PC) order.
- If both U and D are somehow met at the same decision (not possible with positive U and D), no special handling is needed.
- The grid has 2304 sets. Cache entry points by (U, D) so the yearly search stays fast.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekly-breakout-fade-temnov-2015 --match yes` (or `--match no --note "..."`)

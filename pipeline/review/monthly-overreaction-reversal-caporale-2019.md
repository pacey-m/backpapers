# Monthly Overreaction Fade on Dow, Gold, Oil and Currency Futures (`monthly-overreaction-reversal-caporale-2019`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Long-term price overreactions: are markets inefficient? (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, 2019). https://doi.org/10.1007/s12197-018-9464-8
- Found by: openalex (`doi:10.1007/s12197-018-9464-8#monthly-overreaction-reversal`); text used: full text (https://link.springer.com/content/pdf/10.1007/s12197-018-9464-8.pdf), read in memory, references and proofs removed (3,365 characters)
- One of several strategies in this paper: Monthly overreaction reversal: On ES=F, GC=F, CL=F, 6E=F, 6J=F, 6B=F and 6A=F, at each month-end, go against any market whose monthly return is more than one standard deviation from its trailing mean, and hold for one month (rebalance M).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines overreactions for months as well as weeks and states its counter-movement strategy in terms of a generic 'overreaction period', so the monthly version can be built from futures prices. The authors' trading-robot profits were reported only for weekly holding, and their monthly evidence consists of statistical tests.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction); our own choice: Use of CME futures, including six currency futures, and leaving out the stocks and cross rates
- Rule 2: found in the paper (Section 3.1, equation (2)); our own choice: Daily closes used in place of intramonth high and low
- Rule 3: found in the paper (Section 3.1, definitions of overreaction; Section 4 sets 30 periods and 1 sigma); our own choice: Current month excluded from the 30-month window
- Rule 4: found in the paper (Section 3.2, Strategy 1); our own choice: Direction measured from month-end close to month-end close
- Rule 5: found in the paper (Section 3.2, Strategy 1); our own choice: Profit target omitted because its value is not defined
- Rule 6: our own choice: Equal one-ninth allocation per market

## Notes from extraction to coding
Group each market's daily closes by calendar month, dropping NaNs. The decision date is the last session of the current month, so the current month is complete. Require 30 full prior months plus the current one (about 650 sessions, within the history window); if the first month in the window is partial, do not use it, and give weight 0 to any market with fewer than 30 complete prior months. Use the population standard deviation (ddof=0). Prices are back-adjusted, so use only ratios. If a month's lowest close is zero or negative (possible for CL=F around April 2020 or after back-adjustment), leave that month's range out as missing and give no signal when the current month is affected. Require at least 24 valid ranges among the 30 (numeric choice). Return a weight for every instrument on every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monthly-overreaction-reversal-caporale-2019 --match yes` (or `--match no --note "..."`)

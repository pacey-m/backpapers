# Overreaction-Count Fair Value: Trading Gaps from the Implied Monthly Return (`overreaction-frequency-crisis-plastun-2018`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Exploring frequency of price overreactions in the Ukrainian stock market (Alex Plastun, Інна Макаренко, Lyudmila Khomutenko, Yanina V. Belinska, Maryna D. Domashenko, 2018). https://doi.org/10.21511/imfi.15(3).2018.13
- Found by: openalex (`doi:10.21511/imfi.15(3).2018.13`); text used: full text (https://web.archive.org/web/2id_/https://businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/10796/imfi_2018_03_Plastun.pdf), read in memory, references and proofs removed (3,791 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's trading rule (buy or sell when the index return diverges from the value implied by the month's count of 4% daily moves, and close when the gap disappears) needs only daily closes. Ukrainian indices are not in our data, so it is tested on a neighbouring market's ETF, with the unstated thresholds filled in by us.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data and methodology); our own choice: EPOL as the instrument
- Rule 2: found in the paper (Section 3, after Table 1)
- Rule 3: found in the paper (Section 3, after equation (4)); our own choice: 30-month rolling estimation window; no signal without any overreaction
- Rule 4: found in the paper (Section 3, practical implications); our own choice: one residual standard deviation threshold; 100% of NAV
- Rule 5: found in the paper (Section 3, practical implications); our own choice: one residual standard deviation threshold; 100% of NAV
- Rule 6: found in the paper (Section 3, p. 165-166); our own choice: reaching or crossing the implied price on a daily close
- Rule 7: our own choice: replacement of the signal at each month-end and cash when flat

## Notes from extraction to coding
The logic can be stateless. At each date, find the last completed month-end s (s is today if today is the last NYSE session of the month; determine this from the calendar, not from the end of the data window). Run the regression on the 30 months ending at s, using np.linalg.lstsq so that an all-zero column is handled. The residual standard deviation is the sample standard deviation of the 30 residuals (ddof=1). Target price = month-end close before s's month * exp(fitted value for s's month). If s is today, return the new signal's weight. Otherwise, if any close after s up to today has reached the target, return 0; else return the signal weight. Return the current target each day, but avoid daily re-trading just to restore exactly 100% if the engine supports 'no change'. Drop the first partial month in the window. If there are fewer than 30 complete monthly returns, stay flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overreaction-frequency-crisis-plastun-2018 --match yes` (or `--match no --note "..."`)

# Month-End Stock-Bond Rebalancing Fade (SPY/TLT) (`month-end-rebalancing-varna-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Sharpe That Forgot the Cash: Claimed versus Replicated Performance across 252 Systematic Strategies (Rajat Varna, 2026). https://doi.org/10.5281/zenodo.25781296
- Found by: openalex (`doi:10.5281/zenodo.25781296`); text used: full text (https://zenodo.org/records/25781297/files/the-sharpe-that-forgot-the-cash-varna-2026-12-30.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mainly an audit of other strategies' claims, but it reports its own replication of a month-end SPY/TLT rebalancing trade that daily ETF prices can test. The exact rule is barely stated, so this is a loose, low-confidence reconstruction.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.89, annual return: 0.073, annual vol: None
- Where: Section 3 table, row 7 (month-end SPY/TLT rebalancing, S015): the author's replication, net of 5 bps per side, 2007-01 to 2026-11, cash earning zero; annual return is the CAGR. The exact rule behind it is not stated.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, table row 7); our own choice: Trading it as a long-short pair
- Rule 2: found in the paper (Section 3, table row 18); our own choice: Counting sessions with the NYSE holiday calendar
- Rule 3: found in the paper (Section 3, table row 18); our own choice: Month-to-date return as the signal
- Rule 4: found in the paper (Section 3, table row 18); our own choice: Direction of the fade on relative month-to-date return; 50% legs inferred from the proxy's turnover
- Rule 5: found in the paper (Section 3, table row 18); our own choice: Exit at the month's last close
- Rule 6: found in the paper (Section 2, Replication rules); our own choice: Making no change between signal and exit

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules put 100% of NAV in each leg and say sizing is unstated. The borrowed proxy reports 24x annual turnover, and its CAGR 1.26% at Sharpe 0.28 implies about 5% volatility. Both point to gross 100%. Use +50%/-50% legs. (the paper: "SPY/IEF fade last 5d/month, turnover 24x/yr")
- The paper's fade covers the last five days of the month, but the rules earn only four. Month-end dates are known in advance, so decide when 6 sessions remain. The next-close fill then enters with 5 remaining and earns all five; no deviation is needed. (the paper: "SPY/IEF fade last 5d/month")

## Notes from extraction to coding
The function cannot see future dates, so compute NYSE holidays deterministically from the calendar: New Year's Day, MLK Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with the usual weekend observance rules (no Friday closure when 1 January falls on a Saturday). Include one-off closures such as 2018-12-05 and 2025-01-09 only if they were announced before the decision date. Remaining sessions = non-holiday weekdays after today within the same month. Entry decision when this equals 6, exit decision when it equals 1. The previous month-end close is the last row in the price history dated in an earlier month. Return 'no change' on every other day. If either price is missing on the signal day, stay flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review month-end-rebalancing-varna-2026 --match yes` (or `--match no --note "..."`)

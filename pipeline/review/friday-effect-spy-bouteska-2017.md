# Week-of-the-Year Long-Short Calendar (Tunisian Weeks on African Equities) (`friday-effect-spy-bouteska-2017`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Financial market anomalies: evidence from Tunisia stock market (Ahmed Bouteska, Boutheina Regaieg, 2017). https://doi.org/10.18488/journal.1007/2017.7.9/1007.9.238.250
- Found by: openalex (`doi:10.18488/journal.1007/2017.7.9/1007.9.238.250#week-of-year-long-short-calendar`); text used: full text (https://archive.aessweb.com/index.php/5004/article/download/3990/6277), read in memory, references and proofs removed (6,613 characters)
- One of several strategies in this paper: Week-of-year long-short calendar: Weekly rule on an African or emerging-market equity proxy: long in the calendar weeks with significantly positive GARCH coefficients (such as 19, 22, 30, 31, 37, 39 and 53), short in the significantly negative ones (15, 23, 36 and 43), and flat otherwise.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper estimates a return for each of 53 calendar weeks with a GARCH(1,1) dummy regression and says investors can profit from the significant ones, and this can be traded from daily closes. TUNINDEX is not in our data, so the authors' weeks are applied unchanged to an African equity ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract); our own choice: AFK as the proxy for TUNINDEX
- Rule 2: found in the paper (Section 3, p. 241); our own choice: Week 1 starting on 1 January, as the paper's own dates are garbled
- Rule 3: found in the paper (Section 4.1.2, p. 245, text under Table 2); our own choice: Using every starred week and trading it long at 100%
- Rule 4: found in the paper (Section 4.1.2, p. 245, text under Table 2); our own choice: Shorting the significantly negative weeks at 100%
- Rule 5: our own choice: Cash in all weeks without a significant coefficient
- Rule 6: found in the paper (Section 4.1, p. 242); our own choice: Daily decision two weekdays ahead to match the engine's execution delay

## Notes from extraction to coding
Day of year is date.timetuple().tm_yday, and week = (day_of_year - 1) // 7 + 1. The target date is t + 2 weekdays (for example pd.offsets.BDay(2)), and it may fall in the next year, so compute the week from the target date itself. Return 'no change' when the target weight equals the current position, to avoid daily rebalancing trades inside a multi-week block (for example weeks 29-31 and 37-39). No price history is needed for the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review friday-effect-spy-bouteska-2017 --match yes` (or `--match no --note "..."`)

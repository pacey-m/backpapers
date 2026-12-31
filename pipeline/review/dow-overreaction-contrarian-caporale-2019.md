# VIX Fair Value from Dow Overreaction Counts (`dow-overreaction-contrarian-caporale-2019`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: On stock price overreactions: frequency, seasonality and information content (Guglielmo Maria Caporale, Alex Plastun, 2019). https://doi.org/10.2139/ssrn.3198485
- Found by: openalex (`doi:10.2139/ssrn.3198485#vix-fair-value-from-overreaction-counts`); text used: full text (https://www.econstor.eu/bitstream/10419/314075/1/1689564903.pdf), read in memory, references and proofs removed (4,576 characters)
- One of several strategies in this paper: VIX Fair Value from Overreaction Counts: At month-end, compare the VIX with 11.50 + 1.57 times the month's total count of Dow overreactions (daily log return of -0.01 or lower, or 0.01 or higher). Trade VIX futures exposure through VIXY toward the implied value: long if the VIX is below it, short if above, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper does suggest this use: compare the current VIX with the value implied by its regression on the monthly count of Dow overreactions, to infer where the VIX is likely to move. The counts need only daily Dow closes, and VIX exposure can be proxied with VIXY, although the authors give no position or timing rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Methodology, eq. (1))
- Rule 2: found in the paper (Section 4, Empirical results, threshold choice); our own choice: Using -0.01 instead of the stated -0.005 for negative overreactions, to match the paper's reported counts.
- Rule 3: found in the paper (Section 3, Methodology)
- Rule 4: found in the paper (Section 4, Table 11 and eq. (7))
- Rule 5: found in the paper (Section 4, after Table 12); our own choice: Direction of the trade toward the implied value, month-end comparison, and no position on equality.
- Rule 6: our own choice: Instrument, position size, rebalancing and holding period.

## Notes from extraction to coding
Count the returns dated in the decision date's calendar month. The first return of the month uses the last close of the previous month. Compute returns on the ^DJI series after dropping missing values. If ^DJI or ^VIX is missing on the decision date, or the history does not include a close before the month's first session, return no change. No other warm-up is needed. The universe order is VIXY, ^DJI, ^VIX, and only VIXY gets a non-zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dow-overreaction-contrarian-caporale-2019 --match yes` (or `--match no --note "..."`)

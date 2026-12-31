# Buy the S&P 500 After VIX Stress (`vix-stress-buy-helm-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: How Wise Is the Crowd? Timing and Selection Skill of Retail Social-Trading Portfolios (Christopher Helm, 2026). https://doi.org/10.6084/m9.figshare.34781523
- Found by: openalex (`doi:10.6084/m9.figshare.34781523#buy-the-s-p-500-after-vix-stress`); text used: full text (https://figshare.com/articles/preprint/How_Wise_Is_the_Crowd_Timing_and_Selection_Skill_of_Retail_Social-Trading_Portfolios/34781523/1/files/70636383.pdf), read in memory, references and proofs removed (2,878 characters)
- One of several strategies in this paper: Buy the S&P 500 after VIX stress: Check weekly: when ^VIX is above 30, buy the S&P 500 (SPY or ES=F) and hold for about 13 weeks, otherwise stay out. The paper rates the evidence weak to medium, as it rests on only a few stress episodes (hypothesis H4).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports this rule as a volatility-regime finding and as hypothesis H4: S&P 500 returns over the 13 weeks after the VIX is above 30. It needs only weekly closes of the VIX and an S&P 500 ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix D.3); our own choice: Using the Friday VIX close as the week's VIX level for this figure; the 13 weekly values follow from the 13-week holding period.
- Rule 2: found in the paper (Table 3, hypothesis H4)
- Rule 3: found in the paper (Section 5.1); our own choice: Overlapping slices of 1/13 of NAV as the portfolio form of the 13-week forward return.
- Rule 4: found in the paper (Appendix F.6); our own choice: Zero exposure and cash outside stress windows, with no shorts, filters or stops.

## Notes from extraction to coding
Build weekly ^VIX closes from the daily history by taking the last available close in each calendar week (Monday to Friday, for example resample 'W-FRI' with last), including the current week at the decision date. Use the last 13 weekly values. If fewer are available, count the stress weeks among those available and still divide by 13. Skip missing VIX values within a week. Return the target weight every week, and SPY = 0 when the count is zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-stress-buy-helm-2026 --match yes` (or `--match no --note "..."`)

# Weekly 6x6 Momentum Across Futures Markets (`futures-momentum-6x6-phua-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The influence of time, seasonality and market state on momentum: insights from the Australian stock market (Victor Phua, Howard Chan, Robert W. Faff, Robert S. Hudson, 2010). https://doi.org/10.1080/09603107.2010.510463
- Found by: openalex (`doi:10.1080/09603107.2010.510463#6x6-momentum-across-futures`); text used: full text (https://outputs.ncl.ac.uk/articles/journal_contribution/The_Influence_of_Time_Seasonality_and_Market_State_on_Momentum_Insights_from_the_Australian_Stock_Market/34133145/1/files/69710706.pdf), read in memory, references and proofs removed (5,174 characters)
- One of several strategies in this paper: 6x6 momentum across futures: Apply the same weekly 26-week formation, one-week skip and 26 overlapping cohorts to rank futures on equity indices, Treasuries, energy, metals, grains, livestock and currencies (for example ES=F, ZN=F, CL=F, GC=F, ZC=F, LE=F, 6E=F, 6J=F), long the strongest group and short the weakest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its 6x6 momentum rule: 26-week formation, one-week skip, deciles, winners minus losers, 26-week buy-and-hold. It can be applied unchanged to CME futures with daily settlement prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole list of futures markets; the paper uses ASX stocks.
- Rule 2: found in the paper (Section 3, Data and Methodology); our own choice: Deciding on Tuesday's close so the fill is on Wednesday.
- Rule 3: found in the paper (Section 3, Data and Methodology)
- Rule 4: found in the paper (Section 3, Data and Methodology); our own choice: Applying the 5-day filter only to the two formation prices.
- Rule 5: found in the paper (Table 1 caption); our own choice: Rounding of the group size with 35 markets.
- Rule 6: found in the paper (Section 4.2.1)
- Rule 7: found in the paper (Table 1 caption)
- Rule 8: found in the paper (Section 3, Data and Methodology)
- Rule 9: found in the paper (Section 3, Data and Methodology); our own choice: Weekly cohorts following the Wednesday sorting in the table notes, and an equal 1/26 share of current NAV for each cohort.
- Rule 10: our own choice: Proportional scaling to a gross exposure of 2.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules reset each cohort to equal weights every week, labelled 'our choice'. The paper measures holding-period returns as buy-and-hold. Each cohort should start equal-weighted at entry and drift with prices for 26 weeks without reweighting; the net target should be the sum of these drifted cohort positions. (the paper: "The BHAR is reported because it represents the actual return achieved by the momentum strategy")

## Notes from extraction to coding
Return 'no change' unless the decision date d is a Tuesday. All date offsets are calendar days. For j = 0..25: t = d-6-7j and e = t+7 = d+1-7j.

Formation: work on each market's non-missing observations, taking the last one on or before t and the first one on or after t-182, each within 5 days. k = max(1, floor(N/10 + 0.5)). If N < 2 the cohort is empty. Break ties by the order of the instrument list.

Drift: for j = 0, e is after d, so the ratio is 1. For j >= 1, P_i(e) is the first non-missing price on or after e (and on or before d), and P_i(d) is the latest non-missing price on or before d. If there is no price between e and d, use a ratio of 1.

Always divide the cohort sum by 26, including when some cohorts are empty. Do not divide a cohort by its own current value. Apply the gross cap of 2 after netting. The history window of about 700 sessions is more than the roughly 53 weeks needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-momentum-6x6-phua-2010 --match yes` (or `--match no --note "..."`)

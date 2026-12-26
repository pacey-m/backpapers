# Volatility-Slope Timing Across Futures Markets (`vol-slope-futures-neo-2021`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility Timing under Low-Volatility Strategy (Poh Ling Neo, Chyng Wen Tee, 2021). https://doi.org/10.3905/jpm.2021.1.293
- Found by: openalex (`doi:10.3905/jpm.2021.1.293#volatility-slope-timing-across-futures-markets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Volatility-slope timing across futures markets: Monthly, sort futures (ES=F, NQ=F, RTY=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F) into volatility groups and regress last month's group returns on group rank. If the slope is significantly positive, go long the high-volatility group and short the low-volatility group; otherwise hold the reverse spread, with each leg scaled to equal risk.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The volatility-slope timing signal needs only daily prices, so it can be tested on 20 CME futures. It differs from a stock-based main entry in instruments and, through the risk-balanced long-short legs, in return profile.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Build month-ends from the dates in the price history: the previous month-end is the last session in the window whose calendar month is earlier than the decision date's month.
- Sort by volatility ascending with ties broken by ticker order. np.array_split into 5 gives the required group sizes.
- A contract used in the signal groups must have a valid price at both the previous and the current month-end.
- RTY=F history starts later than the others (mid-2017), so it simply stays ineligible until it has 252 returns. Do not forward-fill over missing history or drop rows because of it.
- If fewer than 10 contracts are eligible at either formation date, return all zero weights.
- Regression: x = [1,2,3,4,5], Sxx = 10, slope b = sum((x-3)*y)/10, se = sqrt(SSR/3/10). If se is 0, the state is aggressive only when b > 0.
- Basket returns for leg scaling are the daily cross-sectional mean of the leg's contracts, using their current membership over the last 63 sessions. Use sample standard deviation (ddof=1). If a leg's volatility is zero or NaN, return all zero weights.
- The strategy is stateless: each month's position depends only on the price window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vol-slope-futures-neo-2021 --match yes` (or `--match no --note "..."`)

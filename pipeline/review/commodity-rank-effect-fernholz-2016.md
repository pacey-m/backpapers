# Commodity Rank Effect: Low minus High Normalised Futures Prices (`commodity-rank-effect-fernholz-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Rank Effect for Commodities (Ricardo T. Fernholz, Christoffer Koch, 2016). https://arxiv.org/abs/1607.07510
- Found by: arxiv (`arxiv:1607.07510`); text used: full text (https://arxiv.org/html/1607.07510), read in memory, references and proofs removed (4,411 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define and test a daily long-short portfolio on commodity futures, ranked by price normalised to a common start date. It can be built on 20 of their 30 markets, with the quoted price estimated from futures returns and roll yields.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.232, annual vol: None
- Where: Section 2.1 and abstract: average annual excess return of the quintile-sort low-minus-high portfolio of commodity futures, 2010-2015. No numeric Sharpe ratio is given; it is only described as nearly twice that of the Russell 3000.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, data description); our own choice: Only the 20 of the 30 markets available as CME futures; front contract.
- Rule 2: found in the paper (Section 2.1, data description); our own choice: The base date is the first date of our history, and the quoted price is estimated from back-adjusted returns and roll yields.
- Rule 3: found in the paper (Section 2.1, portfolio construction)
- Rule 4: found in the paper (Section 2.1, portfolio construction)
- Rule 5: found in the paper (Section 2.1, quintile sort); our own choice: 4 markets (20% of 20) instead of 6 (20% of 30); 100% of NAV per leg.
- Rule 6: found in the paper (Section 2.1, quintile sort); our own choice: 4 markets instead of 6; 100% of NAV per leg.
- Rule 7: found in the paper (Section 2.1, portfolio construction); our own choice: Execution at the next session's close.

## Notes from extraction to coding
Use an expanding window (all history so far). The base date is fixed once: the first date in the history where all 20 markets have a non-missing price. It must not move as the window grows.

Signal for market i on day t: s_i = ln(P_i,t / P_i,base) - sum_{d = base+1..t} ry_i,d / 252. P is the back-adjusted close (its ratios are real futures returns). ry is the annualised roll yield as a fraction, positive in backwardation. The minus sign matters: in contango (ry < 0) the quoted price rises relative to the futures return.

Missing values: forward-fill prices. For a missing roll yield, use the last available value, or 0 if there is none yet. Do not clip or smooth the roll yields.

Rank only markets with a price on the decision date. Leg size is n = round(0.2 * N), which is 4 when N = 20. Each long weight is +1/n and each short weight -1/n, so gross exposure is 2. Break ties by the order of the instrument list.

Return target weights on every session. Return all zeros while fewer than 20 sessions have passed since the base date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-rank-effect-fernholz-2016 --match yes` (or `--match no --note "..."`)

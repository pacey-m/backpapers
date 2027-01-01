# Growth-Option Spreads: Low minus High Market Beta and Idiosyncratic Volatility (`growth-option-beta-ivol-ls-kogan-2013`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Firm Characteristics and Stock Returns: The Role of Investment-Specific Shocks (Leonid Kogan, Dimitris Papanikolaou, 2013). https://doi.org/10.1093/rfs/hht026
- Found by: openalex (`doi:10.1093/rfs/hht026`); text used: full text (https://doi.org/10.3386/w17975), read in memory, references and proofs removed (8,392 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's common factor is essentially the average of long-short decile spreads on five characteristics, and two of them (market beta and idiosyncratic volatility) can be computed from daily prices of S&P 500 stocks. Tobin's Q, investment rate and earnings-to-price need accounting data, so this is a partial test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.51, annual return: None, annual vol: None
- Where: Section 5.3: the common factor PC1 (all five characteristics, annual data 1965-2008, gross of costs) has a Sharpe ratio stated as -0.51. PC1 is oriented long the high-beta and high-volatility side, so the sign is flipped to match our direction. The paper gives no Sharpe ratio for a beta and volatility composite alone.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix A, Portfolio construction); our own choice: Forming the portfolio immediately from the last completed year when nothing is held
- Rule 2: found in the paper (Appendix A, Sample); our own choice: S&P 500 members as the stock universe
- Rule 3: found in the paper (Section 4.2); our own choice: Sector ETF proxy for IMC, SPY as the market, and no risk-free rate subtracted
- Rule 4: found in the paper (Section 4.2)
- Rule 5: found in the paper (Section 4.2)
- Rule 6: found in the paper (Appendix A, Portfolios sorted on characteristics); our own choice: Equal weighting within deciles and 50% of NAV per leg
- Rule 7: found in the paper (Section 5.1, idiosyncratic volatility sorts); our own choice: Equal weighting within deciles and 50% of NAV per leg
- Rule 8: found in the paper (Section 5.2); our own choice: Exact equal weighting of only the two price-based spreads, with netting and no rescaling

## Notes from extraction to coding
Formation day: date.month == 12 and (date + one business day).month == 1. The NYSE is open on 31 December whenever it is a weekday, so this identifies the last session. On every other day return 'no change', except when no position is held: then use the last completed calendar year (data cut at its final session) and form the portfolio immediately. Do not re-form it daily.

Weekly closes: take daily closes up to the last session of year t, group by week ending Friday and keep the last close of each week (keep the actual last session date). Returns dated in year t are the observations; the first uses the last close of the previous year as its base. A partial final week counts. Do not forward-fill missing prices. A stock needs at least 50 valid weekly returns, and its regressions use only the weeks where its return exists, with SPY and IMC on the same weeks.

Membership is the set of columns that are index members on the formation date (on a late first formation, the members on the decision date). Decile size is floor(N/10) with N eligible stocks; break ties by ticker name. Both rankings use the same eligible set. Exclude SPY and the five sector ETFs from ranking. If a held stock stops trading, leave its handling to the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review growth-option-beta-ivol-ls-kogan-2013 --match yes` (or `--match no --note "..."`)

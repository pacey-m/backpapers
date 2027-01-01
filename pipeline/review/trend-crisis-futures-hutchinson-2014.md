# Diversified Futures Trend Following (1 to 12 Month Signals) (`trend-crisis-futures-hutchinson-2014`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Is This Time Different? Trend-Following and FinancialCrises (Mark C. Hutchinson, John J. O’Brien, 2014). https://doi.org/10.3905/jai.2014.17.2.082
- Found by: openalex (`doi:10.3905/jai.2014.17.2.082`); text used: full text (https://www.ucc.ie/en/media/research/centreforinvestmentresearch/wp/TrendFollowingFeb2014.pdf), read in memory, references and proofs removed (4,344 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define their diversified 1-to-12-month trend portfolio in full and report its returns. It can be built on most of their markets across all four asset classes, with currency crosses formed from CME currency futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.11, annual return: 0.1122, annual vol: 0.1012
- Where: Exhibit 7, Panel B (January 1980 to June 2013), row 'FULL', column 'All': diversified portfolio after transaction costs, before management and incentive fees, at a 40% per-market volatility target. Our target is 20%, so return and volatility are not directly comparable. Panel A (1925-2013) gives a Sharpe ratio of 1.50 before fees and 1.10 after fees.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Futures returns section, p. 7); our own choice: Only the markets available as CME futures are traded.
- Rule 2: found in the paper (Appendix A.3, Currencies, p. 25); our own choice: Only eight currencies, and pair returns are built from CME futures returns.
- Rule 3: found in the paper (Methodology, Trend following portfolios, p. 11)
- Rule 4: found in the paper (Methodology, Trend following portfolios, p. 10); our own choice: A zero return gives a zero signal.
- Rule 5: found in the paper (Methodology, equation 3, p. 11)
- Rule 6: found in the paper (Methodology, Ex-ante volatility, p. 12); our own choice: The decision day's return is included in the estimate.
- Rule 7: found in the paper (Methodology, equation 4, p. 11); our own choice: Target volatility of 20% instead of the paper's 40%.
- Rule 8: found in the paper (Methodology, p. 12)
- Rule 9: our own choice: The whole rule: netting the pair positions into currency futures is how we hold the crosses.
- Rule 10: our own choice: The whole rule: the paper has no gross exposure cap.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade seven currencies only against the US dollar. The paper trades currency crosses: forwards for all pairs of its currencies (Data section and Appendix A.3). Compute signals and volatility for every pair of USD and the available currencies, equal-weight the pairs within the currency class, and net the legs into the CME futures. (the paper: "Forwards are created for all currency pairs from spot data")

## Notes from extraction to coding
Month-end values are those of the last session of each calendar month in the history. On a decision date the current session is month-end 0, and 13 month-end values are needed for all twelve lookbacks. Build a cumulative index for every instrument from daily returns; for a pair, compound (1 + r_X) / (1 + r_Y) - 1 over dates where both legs have a return (for USD, r = 0). Never use price differences or price levels. An instrument is valid only if it has all 13 month-end values and a finite, positive volatility (require at least about 252 daily returns, our choice); a pair needs this for its joint history. Volatility can be computed as returns.ewm(com=60).var(bias=True) times 261, then square-rooted. Class counts use only the instruments valid on that date. If a whole class has none, its quarter stays unused. Net the currency legs first, then apply the gross cap to the final futures weights. All CME currency futures are quoted as USD per foreign unit, so a long future is long the foreign currency (including 6J, 6C and 6S).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trend-crisis-futures-hutchinson-2014 --match yes` (or `--match no --note "..."`)

# Idiosyncratic Volatility Long-Short (IVOL Portfolio) (`overconfidence-momentum-ls-daniel-2015`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Overconfident Investors, Predictable Returns, and Excessive Trading (Kent Daniel, David A. Hirshleifer, 2015). https://doi.org/10.1257/jep.29.4.61
- Found by: openalex (`doi:10.1257/jep.29.4.61#low-idiosyncratic-volatility-long-short`); text used: full text (https://www.nber.org/papers/w21945.pdf), read in memory, references and proofs removed (14,795 characters)
- One of several strategies in this paper: Low Idiosyncratic Volatility Long-Short: Each month, go long the S&P 500 stocks with the lowest idiosyncratic volatility of daily returns over the past month and short those with the highest (the paper's IVOL portfolio, following Ang et al. 2006, with market-model residuals as a price-only choice).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines an IVOL long-short portfolio (monthly, lowest against highest idiosyncratic volatility of the past month's daily returns, measured as in Ang et al. 2006). It can be built from daily prices of S&P 500 members, with ETF proxies for the factors.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.3, description of the seventh portfolio); our own choice: S&P 500 members as the candidate universe; deciding on the last session of the month
- Rule 2: found in the paper (Section 2.3, description of the IVOL portfolio); our own choice: ETF proxies for the market, size and value factors
- Rule 3: found in the paper (Section 2.3, description of the IVOL portfolio); our own choice: Minimum of 15 daily returns
- Rule 4: found in the paper (Section 2.3, description of the IVOL portfolio); our own choice: Quintile breakpoints (from Ang et al., not restated in the paper)
- Rule 5: found in the paper (Section 2.3, introduction to the seven portfolios); our own choice: Equal weighting within each side and 100% of NAV per side
- Rule 6: found in the paper (Section 2.3, description of the IVOL portfolio); our own choice: One-month holding period with no overlapping portfolios

## Notes from extraction to coding
Compute returns on the price window without forward-filling (pct_change(fill_method=None)). The first return of the month uses the last close of the previous month. Count only days on which the stock and all four ETFs have returns. One numpy.linalg.lstsq per stock, or one joint solve for stocks with complete data, is fine. Break ties by ticker name so the result is deterministic. Exclude the four ETF columns from the ranking. If there are fewer than 5 eligible stocks, return all zeros. Make sure floating-point rounding does not push gross exposure above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overconfidence-momentum-ls-daniel-2015 --match yes` (or `--match no --note "..."`)

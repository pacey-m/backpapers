# Characteristic-Balanced Volatility-Factor Loading Spread in S&P 500 Stocks (`ivol-loading-balanced-li-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Low-Volatility Anomaly: Market Evidence on Systematic Risk vs. Mispricing (Xi Li, Rodney N. Sullivan, Luis García‐Feijóo, 2016). https://doi.org/10.2469/faj.v72.n1.6
- Found by: openalex (`doi:10.2469/faj.v72.n1.6#characteristic-balanced-ivol-loading-spread`); text used: full text (https://ivey.uwo.ca/media/3v1lsjhb/the-low-volatility-anomaly-market-evidence-on-systemic-risk-vs-mispricing.pdf), read in memory, references and proofs removed (4,391 characters)
- One of several strategies in this paper: Characteristic-balanced IVOL-loading spread: Monthly, within two size by three idiosyncratic-volatility groups of stocks, buy the value-weighted quintile with the highest pre-formation loading on the low-minus-high volatility factor and short the lowest, combining the six spreads equally (Tables 5-6, Figure 2). Loadings come from 36-month rolling regressions (24 minimum) on the Fama-French factors plus that factor, using its current constituent weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors form and report a zero-investment portfolio that is long high and short low volatility-factor loadings within size and volatility groups. It can be built from S&P 500 prices and market values, and its signal (a factor loading with volatility held roughly constant) differs from the library's volatility-level spread.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Double-Sorting on Both Characteristics and Factor Loadings, p. 42)
- Rule 2: found in the paper (Data and Sample, p. 38); our own choice: ETF proxies for the Fama-French factors and ^IRX divided by 252 as the daily T-bill rate
- Rule 3: found in the paper (Data and Sample, p. 38); our own choice: size and IVOL breakpoints taken from S&P 500 members instead of NYSE breakpoints
- Rule 4: found in the paper (Data and Sample, p. 38); our own choice: rescaling of weights when a constituent has no return in a past month
- Rule 5: found in the paper (Data and Sample, p. 38); our own choice: ETF factor proxies and ^IRX divided by 1200 as the monthly T-bill rate
- Rule 6: found in the paper (Double-Sorting on Both Characteristics and Factor Loadings, p. 42); our own choice: median of S&P 500 members as the size breakpoint
- Rule 7: found in the paper (Double-Sorting on Both Characteristics and Factor Loadings, p. 42)
- Rule 8: found in the paper (Discussion of Table 6, p. 45); our own choice: handling of cells with fewer than five stocks

## Notes from extraction to coding
Weights for VTI, IWM, IWB, IWD, IWF and ^IRX are always 0, and these tickers are not part of the stock cross-section.

History: the rule needs at least 24 monthly returns (25 month-end closes) and uses up to 36 (37 month-end closes, about 780 sessions). Do not make 36 months a hard requirement: ask for what the 24-month minimum needs and use up to 36 when present. Stock prices begin in 2016, so the first valid decision should be around January 2018. Return 'no change' or all cash before that.

Do not forward-fill missing prices to create returns. The factor history uses the current constituents' past prices, including months before a company joined the index.

The factor weights (rule 3) use size terciles, while the traded cells (rule 6) use a two-way median split. Both use the same IVOL tercile breakpoints, computed over all eligible stocks with an IVOL, including stocks that later lack 24 monthly returns. Size breakpoints are also computed over that set. A stock with fewer than 24 returns still counts in the factor weights but gets no loading.

The factor history is the same for all stocks, so compute it once per decision date. Each stock's regression uses only the months where that stock has a return.

Quintiles: rank by loading with ties broken by ticker, then split into five groups of near-equal count. The result must have a gross exposure of no more than 2.0, so guard against floating-point excess.

Total excess returns: subtract the T-bill rate from stock and VTI returns only, not from the IWM-IWB or IWD-IWF spreads.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ivol-loading-balanced-li-2016 --match yes` (or `--match no --note "..."`)

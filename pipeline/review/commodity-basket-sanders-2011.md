# Equal-Weighted Commodity Futures Basket, Rebalanced Monthly (`commodity-basket-sanders-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: 'Investing' in Commodity Futures Markets: Are the Lambs Being Led to Slaughter? (Dwight R. Sanders, Scott H. Irwin, 2011). https://doi.org/10.22004/ag.econ.285338
- Found by: openalex (`doi:10.22004/ag.econ.285338`); text used: full text (https://ageconsearch.umn.edu/record/285338/files/confp16-11.pdf), read in memory, references and proofs removed (4,596 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors form an equal-weighted, monthly rebalanced, long-only portfolio of commodity futures and report its returns, and nine of the ten markets in their main portfolio are available as futures. It is a passive allocation with no timing signal, but it is their own tested portfolio.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.036, annual vol: None
- Where: Table 4 (p. 13), 'Equally Weighted Index, 10 Commodities', column 'All': annualised geometric return 1961-2010. No Sharpe ratio or volatility is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Returns to Portfolios of Futures Markets, p. 7); our own choice: Dropping oats (not available) and using CME look-alikes for cotton, sugar and cocoa.
- Rule 2: found in the paper (Returns to Portfolios of Futures Markets, p. 7); our own choice: Handling of a market with no price on the decision date.
- Rule 3: found in the paper (Introduction, p. 2)
- Rule 4: found in the paper (Returns to Individual Futures Markets, p. 5); our own choice: The engine's roll schedule replaces the month-before-expiry roll of the paper's example.

## Notes from extraction to coding
No lookback is needed: the first month-end with prices can already set the weights. Return the full target weight vector on every monthly rebalance date, so that drifted weights are reset to equal. A market counts as available if it has a non-missing price on the decision date. Do not use price levels, since the futures series are back-adjusted.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-basket-sanders-2011 --match yes` (or `--match no --note "..."`)

# Sharpe-Maximising Long-Short VIX Futures Allocation from a Component Volatility Model (`vix-etn-meanrev-allocation-mencia-2017`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Volatility-Related Exchange Traded Assets: An Econometric Investigation (Javier Mencía, Enrique Sentana, 2018). https://doi.org/10.1080/07350015.2016.1216852
- Found by: openalex (`doi:10.1080/07350015.2016.1216852`); text used: full text (https://www.cemfi.es/ftp/wp/1501.pdf), read in memory, references and proofs removed (5,835 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal needs only the daily VIX and returns on the short- and mid-term VIX futures indices, which VIXY and VIXM proxy. The paper prints its model estimates, so the model can run without the long estimation history the engine cannot supply.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.868, annual return: None, annual vol: None
- Where: Table 2, row GSNP-SR, column SR (annualised), sample 1 January 2008 to 27 February 2014, with daily re-estimated parameters (working paper CEMFI 1501).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.2); our own choice: VIXY and VIXM as proxies; minimum of 250 sessions
- Rule 2: found in the paper (Section 4.1 and Table 1); our own choice: parameters frozen at Table 1 values instead of daily re-estimation
- Rule 3: found in the paper (Section 3.1); our own choice: starting values of the filter
- Rule 4: found in the paper (Section 2.1)
- Rule 5: found in the paper (Section 3.2, Propositions 3 and 4)
- Rule 6: found in the paper (Section 4.1); our own choice: settlement calendar, weekday counts and roll weights taken from the standard S&P index method
- Rule 7: found in the paper (Section 4.1); our own choice: error rebuilt as a decayed sum of return differences
- Rule 8: found in the paper (Section 4.2); our own choice: numerical grid; form of the error term in the mean
- Rule 9: found in the paper (Section 4.2)
- Rule 10: found in the paper (Section 4.2)

## Notes from extraction to coding
Quadrature: use a fixed z grid, for example 1201 equally spaced points from max(1e-6, nu-10*sqrt(nu)) to nu+14*sqrt(nu). Compute the log Gamma kernel relative to its maximum (or subtract math.lgamma(nu)) to avoid overflow, multiply by p(z)^2 and normalise the weights to sum to 1. Do the same with dQ for k. The grid, psi and k are constants and can be computed once. The real-measure density is deliberately non-Gamma, with a fatter right tail. Sanity checks: psi is near 1/115, and k is slightly above 1.

In rule 6, F_{t+1}(n-1) uses the state (q_{t+2}, s_{t+2}), updated with the V_{t+1} in question (realised for the pricing error, each grid value for the forecast). F_{t+1}(0) = V_{t+1}; it only arises with zero quantity on the day before settlement. On a settlement day t = S0, S1 is the next month's settlement, so w = (number of weekdays in the period - 1) / that number.

Iterate the 2x2 recursion once up to the largest maturity (about 150 weekdays) and cache the matrix powers and constant terms, so that the quadrature can be vectorised. Compute m_t over history with the same function. If the VIX falls to Delta or below (not expected), floor X_t at a small positive number. If g is zero or not finite, hold no position. Weights have gross exposure exactly 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-etn-meanrev-allocation-mencia-2017 --match yes` (or `--match no --note "..."`)

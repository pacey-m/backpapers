# Adaptive Time-Series Momentum across Futures Markets (`atsmom-futures-guobuzaite-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Can Economic Factors Improve Momentum Trading Strategies? The Case of Managed Futures during the COVID-19 Pandemic (Renata Guobužaitė, Deimantė Teresienė, 2021). https://doi.org/10.3390/economies9020086
- Found by: openalex (`doi:10.3390/economies9020086#adaptive-time-series-momentum`); text used: full text (https://www.mdpi.com/2227-7099/9/2/86/pdf?version=1622199681), read in memory, references and proofs removed (8,356 characters)
- One of several strategies in this paper: Adaptive time-series momentum: Daily volatility-scaled futures portfolio whose signal in each market is the average sign of past returns over all lookbacks from 10 to 260 sessions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its adaptive time-series momentum portfolio and reports its returns, and most of its futures markets are available. Its signal follows the overall trend across all horizons, unlike the slow-minus-fast spread already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.027, annual return: 0.003, annual vol: 0.103
- Where: Table 1, column ATSMOM: the 54-futures portfolio, January 2010 to December 2020, which the text says includes average transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Methodology, data paragraph; Table A1); our own choice: Representing the two E-mini duplicates by second slots in CL=F and 6E=F; dropping unavailable contracts.
- Rule 2: found in the paper (Section 3, below equation (1))
- Rule 3: found in the paper (Section 3, equation (1) and comparison with TSMOM); our own choice: Following the formula's 10 to 260 range over the text's 10 to 251.
- Rule 4: found in the paper (Section 3, comparison of equations (1) and (3)); our own choice: Not applying the outer sign that the printed formula appears to show.
- Rule 5: found in the paper (Section 3, equation (2) and following text); our own choice: Using the simple 60-day mean as the mean return.
- Rule 6: found in the paper (Section 3, text below equation (2))
- Rule 7: found in the paper (Section 3, literature on time-series momentum aggregation); our own choice: Counting CL=F and 6E=F twice.
- Rule 8: our own choice: The whole rule: proportional scaling to a gross exposure of at most 2.

## Notes from extraction to coding
Compute returns and lookback ratios from the back-adjusted series; never use price levels otherwise. Each market needs at least 260 closes (for t = 260, compare the close on d with the close 259 sessions earlier). If a market lacks history or its volatility is zero or NaN, give it weight 0 and keep L = 38. Do not add a volatility floor or a position cap beyond the gross limit of 2. Apply the gross scaling after combining the duplicate slots. Rebalance every session to the new targets. The EWMA weights 0.6 * 0.4^k are not renormalised (they sum to essentially 1).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review atsmom-futures-guobuzaite-2021 --match yes` (or `--match no --note "..."`)

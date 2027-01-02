# Volatility-Capped Trend Following on Country Equity ETFs (`country-etf-trend-khaybullina-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Machine Learning and Dynamic Risk Allocation in Trend Following (Alina Khaybullina, 2026). https://doi.org/10.5281/zenodo.22646643
- Found by: openalex (`doi:10.5281/zenodo.22646643`); text used: full text (https://zenodo.org/records/22646644/files/Machine_Learning_Dynamic_Risk_Allocation_Alina_Khaybullina.pdf), read in memory, references and proofs removed (1,789 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's headline machine-learning overlay cannot be rebuilt because its features, hyperparameters and decision threshold are not published. Its own baseline trend rule is defined in full, tested and reported, and it can be copied on the same eight ETFs, with a T-bill ETF holding the cash.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.315, annual return: 0.04463, annual vol: 0.0788
- Where: Table 1 (Section 5.1), row 'Baseline trend', 2016-2025 evaluation after 3 bp one-way costs. The Sharpe ratio is on monthly returns in excess of cash, and uninvested capital earns the three-month yield.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1); our own choice: BIL as the cash instrument
- Rule 2: found in the paper (Section 3.1)
- Rule 3: found in the paper (Section 2.2); our own choice: 365-day accrual basis; ^IRX as the yield source
- Rule 4: found in the paper (Section 3.1); our own choice: sample standard deviation and square root of 252 annualisation
- Rule 5: found in the paper (Section 2.2); our own choice: holding the cash in the BIL ETF
- Rule 6: found in the paper (Section 3.1)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules leave unused weight in cash earning nothing, but the paper credits it with the three-month yield. This isn't forced, since T-bill ETFs are available. Put all unallocated weight (ineligible sleeves and volatility cuts) into a T-bill ETF such as BIL, rebalanced monthly, and update the deviation. (the paper: "Cash accrues by calendar day at the lagged three-month yield.")

## Notes from extraction to coding
- ^IRX is quoted in percent (4.5 means 4.5% a year). Forward-fill missing ^IRX values onto the ETF sessions. Use any near-zero or slightly negative values as they are.
- Cash return for a decision at row t: product over k = t-251..t of (1 + y[k-1]/100 * (date[k]-date[k-1]).days/365), minus 1. This uses y[t-252] through y[t-1].
- The ETF return is P[t]/P[t-252]-1, which needs 253 closes. An ETF without 253 closes or 61 closes for volatility gets weight 0.
- Volatility uses the 60 most recent daily simple returns, including day t, with ddof=1.
- The divisor stays 8 whatever the number of eligible funds.
- BIL weight = max(0, 1 - sum of the eight ETF weights). BIL gets no trend test or volatility scaling. ^IRX weight is always 0.
- The engine's normal next-session-close execution matches the paper. The final liquidation in the paper needs no code.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-etf-trend-khaybullina-2026 --match yes` (or `--match no --note "..."`)

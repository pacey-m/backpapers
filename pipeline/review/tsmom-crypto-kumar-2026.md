# Volatility-Scaled Time-Series Momentum in Bitcoin and Ether (`tsmom-crypto-kumar-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: TIME-SERIES MOMENTUM IN CRYPTOCURRENCY MARKETS: A PRE AND POST SPOT BITCOIN ETF ANALYSIS (B. Monica Jenefer M Pranav Kumar, 2026). https://doi.org/10.5281/zenodo.19671501
- Found by: openalex (`doi:10.5281/zenodo.19671501`); text used: full text (https://zenodo.org/records/19671502/files/TIME-SERIES%20MOMENTUM%20IN%20CRYPTOCURRENCY%20MARKETS%20A%20PRE%20AND%20POST%20SPOT%20BITCOIN%20ETF%20ANALYSIS.pdf), read in memory, references and proofs removed (1,308 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a monthly, volatility-scaled time-series momentum rule whose signal needs only daily prices. Only its crypto exposure can be traded here, because crypto cannot be mixed with SPY and GLD, so this is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.823, annual return: 0.1803, annual vol: 0.2346
- Where: Table 1, p. 2, pre-ETF column (2018 to January 2024) of the TSMOM portfolio including SPY and GLD, not a crypto-only portfolio. Post-ETF Sharpe is 1.223 and no full-period figure is given. Table 2 reports a different pre-ETF annual return (10.65%).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Methodology, p. 2); our own choice: Restricting the traded universe to BTC-USD and ETH-USD.
- Rule 2: found in the paper (Methodology, p. 1); our own choice: Switching at the month-end of January 2024 and using BTC-USD and its history for the IBIT and FBTC slices.
- Rule 3: found in the paper (Methodology, p. 1)
- Rule 4: found in the paper (Methodology, p. 1); our own choice: Annualisation by the square root of 252 and the use of simple daily returns.
- Rule 5: found in the paper (Methodology, p. 1); our own choice: The position size is also fixed at month-end rather than updated daily.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules keep bitcoin and ether at half each throughout. The paper equal-weights every asset, including bitcoin funds IBIT and FBTC from January 2024. BTC-USD can carry their slices, so from then weight bitcoin 3/4 and ether 1/4, each still signed and volatility-scaled. (the paper: "The portfolio is the equal-weighted average across all assets.")

## Notes from extraction to coding
Crypto calendar, month-end decisions. Slices depend on the decision date: BTC 0.5 and ETH 0.5 before 2024-01-31; BTC 0.75 and ETH 0.25 on decision dates on or after 2024-01-31. Each coin needs at least 253 closes (for the 252-session return) and 61 closes (for 60 returns); give a coin weight 0 if it lacks them or if its volatility is zero or NaN, and keep the other coin's slice unchanged (do not reassign). A return of exactly zero gives a short signal. Use the sample standard deviation (ddof=1). Annualise with sqrt(252) as the rules say, not 365. Do not add costs, stops or filters.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tsmom-crypto-kumar-2026 --match yes` (or `--match no --note "..."`)

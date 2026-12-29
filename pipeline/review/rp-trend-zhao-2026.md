# Risk Parity with a 200-Day Trend Filter on Stocks, Treasuries and Gold (`rp-trend-zhao-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: The Overnight Gap Reversal Anomaly in US Equity Sectors: Microstructure Evidence, Multi-Factor Alpha, and Portable Alpha Integration with Multi-Asset Risk Parity (2000–2026) (Shaofeng Zhao, 2026). https://doi.org/10.5281/zenodo.25434509
- Found by: openalex (`doi:10.5281/zenodo.25434509#risk-parity-with-200-day-trend-filter-spy-tlt-gld`); text used: full text (https://zenodo.org/records/25434510/files/Overnight_Gap_Reversal_US_Equity_Sectors_Quantpedia_2027.pdf), read in memory, references and proofs removed (1,379 characters)
- One of several strategies in this paper: Risk parity with 200-day trend filter (SPY, TLT, GLD): Monthly, weight SPY, TLT and GLD by inverse 63-day volatility, and move an asset's share to cash when its price is below its 200-day simple moving average at the signal date. Trades execute at the close one session after the month-end signal.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Section 5.1 defines the core sleeve in full (inverse 63-day volatility weights on SPY, TLT and GLD with a 200-day moving-average filter into Treasury bills, monthly, one-day lag), and Table 7 reports it on its own. It needs only daily closes of liquid ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.757, annual return: 0.0742, annual vol: 0.0754
- Where: Table 7, p. 9, row 'Core Macro RP + 200d Trend': Nov 2005 to Dec 2026, net of 10 bps one-way costs; filtered share held in T-bills.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, item 1, p. 9); our own choice: Sample standard deviation of simple daily returns
- Rule 2: found in the paper (Section 5.1, item 1, p. 9)
- Rule 3: found in the paper (Section 5.1, item 1, p. 9); our own choice: Adjusted closes and inclusion of the signal date in the average; BIL as the Treasury bill holding
- Rule 4: found in the paper (Section 5.1, item 1, p. 9)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules leave a filtered-out asset's weight as uninvested cash earning nothing. The paper moves it into 13-week Treasury bills. A T-bill ETF such as BIL or SHV is available, so the rule should buy it with that weight (cash only before the ETF existed). (the paper: "its core allocation shifts defensively into 13-week Treasury Bills (^IRX)")

## Notes from extraction to coding
Call on the last session of each month. Use the last 64 closes to get 63 returns, and the last 200 closes (including today) for the average. Apply the filter after normalising the inverse-volatility weights, with no renormalisation; BIL's weight is the sum of the filtered-out base weights (0 if none), so total weight is 1. BIL has no volatility or trend calculation. If any of SPY, TLT or GLD lacks 200 closes, put 100% in BIL (this should not happen with the warm-up). The one-session execution lag is the engine's default, so do not add another lag.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rp-trend-zhao-2026 --match yes` (or `--match no --note "..."`)

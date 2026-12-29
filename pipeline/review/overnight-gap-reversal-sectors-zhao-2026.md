# Overnight Gap Reversal in US Sector ETFs (long-short, 126 days) (`overnight-gap-reversal-sectors-zhao-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: The Overnight Gap Reversal Anomaly in US Equity Sectors: Microstructure Evidence, Multi-Factor Alpha, and Portable Alpha Integration with Multi-Asset Risk Parity (2000–2026) (Shaofeng Zhao, 2026). https://doi.org/10.5281/zenodo.25434509
- Found by: openalex (`doi:10.5281/zenodo.25434509`); text used: full text (https://zenodo.org/records/25434510/files/Overnight_Gap_Reversal_US_Equity_Sectors_Quantpedia_2027.pdf), read in memory, references and proofs removed (1,379 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal needs only daily opening and closing prices of nine liquid sector ETFs, which the intraday data supplies from 2016. The authors' long-short rule, including its one-day execution lag, can be built as stated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.355, annual return: 0.0584, annual vol: 0.115
- Where: Table 2, p. 5: -OVN 126d, long-short market-neutral, 2000-2026, 1-day lag, net of 10 bps one-way, including T-bill interest on collateral (Sharpe and CAGR). Volatility of about 11.5% is from the text of Section 5.1, p. 9.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, p. 2)
- Rule 2: found in the paper (Section 2, p. 2)
- Rule 3: found in the paper (Section 3.1, step 1, p. 4)
- Rule 4: found in the paper (Section 3.1, step 2, p. 4); our own choice: tie-breaking order
- Rule 5: found in the paper (Section 3.1, step 3, p. 4)

## Notes from extraction to coding
Use one bar per day, with the decision time "close-1". A session is the first of its month if its month differs from that of the previous session. At that time, use only bars up to and including the previous session (the month-end). Never use the current day's bar. You need 126 overnight returns, so 127 daily closes ending at the month-end; if any ETF lacks them, stay flat (return no change before the first trade).

Splits and dividends matter. Several of these ETFs split 2-for-1 in December 2025, and all pay quarterly dividends that fall in the overnight leg. Take r_itd from the raw open and close of the same day, and r_tot from adjusted closes if the engine provides them. If the bars are already fully adjusted, r_ovn = open(k) / close(k-1) - 1 is equivalent. If only unadjusted bars are available, correct split ratios so that no artificial -50% overnight return enters the signal, and record the missing dividend adjustment as a deviation.

Target weights are exactly +1/3 and -1/3, so gross exposure is 2.0. Guard against floating-point sums slightly above 2. Positions drift between monthly trades and are not reset.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overnight-gap-reversal-sectors-zhao-2026 --match yes` (or `--match no --note "..."`)

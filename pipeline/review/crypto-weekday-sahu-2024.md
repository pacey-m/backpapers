# Crypto Day-of-the-Week Effects (Significant Pandemic-Era Weekdays) (`crypto-weekday-sahu-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Exploring Calendar Anomalies and Volatility Dynamics in Cryptocurrencies: A Comparative Analysis of Day-of-the-Week Effects before and during the COVID-19 Pandemic (Sonal Sahu, Alejandro Fonseca Ramírez, Jong‐Min Kim, 2024). https://doi.org/10.3390/jrfm17080351
- Found by: openalex (`doi:10.3390/jrfm17080351`); text used: full text (https://www.mdpi.com/1911-8074/17/8/351/pdf?version=1723474734), read in memory, references and proofs removed (12,250 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms no portfolio and reports no trading earnings, but it tests day-of-the-week effects on daily crypto returns and reports which weekdays are significantly positive or negative. That pattern can be traded directly with daily crypto closes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract); our own choice: Fixed 1/8 slot per coin, long/short sizing and cash otherwise
- Rule 2: found in the paper (Section 3.2, p. 5); our own choice: Deciding two days ahead of the measured weekday, as the engine's execution requires
- Rule 3: found in the paper (Section 4, p. 14 and Table 12); our own choice: Trading the finding as a long position
- Rule 4: found in the paper (Section 4, p. 14 and Table 12); our own choice: Trading the finding as a long position
- Rule 5: found in the paper (Table 12, p. 16, Ethereum row); our own choice: Following the table (Thursday) over the text (Friday); trading it as long
- Rule 6: found in the paper (Section 4, p. 14 and Table 12); our own choice: Trading the finding as a short position
- Rule 7: found in the paper (Section 4, p. 14 and Table 12); our own choice: Trading the finding as a long position
- Rule 8: found in the paper (Section 4, p. 17 and Table 12); our own choice: Trading the signs as long and short positions
- Rule 9: found in the paper (Section 4, p. 17 and Table 12); our own choice: Short on the negative day and long on the positive days
- Rule 10: found in the paper (Table 12, p. 16, Binance USD row); our own choice: Trading the significant signs as long and short positions
- Rule 11: found in the paper (Section 4, p. 15); our own choice: No filter, stop or scaling

## Notes from extraction to coding
Compute the target weekday as (decision date + 2 calendar days).weekday(), with Monday=0. Return the full weight vector on every daily call, so positions that are not listed for the target day are closed. Consecutive listed days with the same sign (for example USDC Friday to Sunday) keep the position. If a coin has no valid price on the decision date (notably BUSD-USD, or SOL-USD before its listing), set its weight to 0 and do not redistribute its slot. No lookback is needed. Gross exposure never exceeds 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-weekday-sahu-2024 --match yes` (or `--match no --note "..."`)

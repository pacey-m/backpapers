# Cross-Sectional Same-Weekday Seasonality in Cryptocurrencies (`crypto-weekday-seasonality-long-2020`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Seasonality in the Cross-Section of Cryptocurrency Returns (Huaigang Long, Adam Zaremba, Ender Demir, Jan Jakub Szczygielski, Mikhail Vasenin, 2020). https://doi.org/10.1016/j.frl.2020.101566
- Found by: openalex (`doi:10.1016/j.frl.2020.101566`); text used: full text (https://repository.up.ac.za/bitstreams/43ef1895-818c-44bb-9c3c-848aa9f670f5/download), read in memory, references and proofs removed (672 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal needs only daily crypto closes: rank coins by their average return on the same weekday over the past 20 weeks and trade the top quintile against the bottom. The paper trades only cryptocurrencies, which the engine supports directly, so no ETF proxy is needed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data and Variables); our own choice: The specific list of 38 coins.
- Rule 2: found in the paper (Section 4.1, Portfolio Sorts); our own choice: The two-day alignment between decision and earned return, forced by the engine's next-close execution.
- Rule 3: found in the paper (Section 2, Data and Variables, equation (1))
- Rule 4: found in the paper (Section 2, Data and Variables); our own choice: Requiring all 20 past returns and a close on the decision date.
- Rule 5: found in the paper (Section 3.1, Time-Series Tests); our own choice: Rounding with floor(N/5) and tie-breaking by ticker.
- Rule 6: found in the paper (Table 2 caption); our own choice: Scaling each leg to 100% of NAV.

## Notes from extraction to coding
The calendar is daily with no gaps, so positional offsets work: with the last row at position i (day d), the signal days are positions i-(7k-2) for k=1..20, and each return also needs the row before it, so at least 140 rows are needed. Do not forward-fill missing prices to create returns: a coin with a NaN in any needed price is ineligible. A coin with no history yet is simply not eligible. Return an explicit all-zero weight vector when fewer than 20 coins are eligible. Gross exposure is exactly 2, so guard against floating-point sums above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-weekday-seasonality-long-2020 --match yes` (or `--match no --note "..."`)

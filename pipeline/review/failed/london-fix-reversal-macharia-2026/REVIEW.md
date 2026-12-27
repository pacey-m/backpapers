# Reversal After the London 4pm Currency Fix (`london-fix-reversal-macharia-2026`)

- Outcome: **failed** on 2026-12-27 (AI-generated, unverified)
- Paper: The Merchant's Ledger of the Market: What One Caravan, Two Machines and Four Million Tests Learned About Price, Crowds and Time (Derrick Macharia, 2026). https://doi.org/10.5281/zenodo.25613656
- Found by: openalex (`doi:10.5281/zenodo.25613656#london-4pm-fix-reversal`); text used: open-access PDF (https://zenodo.org/records/25613657/files/The_Merchants_Ledger_of_the_Market_v1.0.pdf), read in memory, references and proofs removed (2,241 characters)
- One of several strategies in this paper: London 4pm fix reversal: Intraday on currency ETFs (FXE, FXB, FXA, FXY): trade against the price move of the last ten minutes before the 16:00 London benchmark (normally 11:00 US Eastern) and exit a few minutes afterwards, once a day.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only 1-minute prices of US-listed currency ETFs, which the intraday engine has. It is a separate signal from the Tokyo payment-day trade: a daily short-term reversal around the London benchmark, on other currencies and at another time of day.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 1-minute bars with decision times "11:00", "11:04", "12:00" and "12:04" (US Eastern).

Compute F from the calendar date alone. Find the second Sunday of March, the last Sunday of March, the last Sunday of October and the first Sunday of November for that year. F = 12:00 if second_sun_mar <= date < last_sun_mar or last_sun_oct <= date < first_sun_nov; otherwise F = 11:00.

'Price at time T' means the close of the latest bar of the same day that has completed by T. Check the engine's bar timestamp convention so that no bar ending after the decision time is used. If an ETF had no trade in a minute, use the most recent earlier trade of that day. If there is none at or before F-10, or no trade after F-10 up to F, the weight is 0 (the latter gives a zero return anyway).

Return 'no change' for the two calls that do not apply on a given day. At F+4 always return zero weights for all four ETFs.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: FXA: no trades on 1 session(s), first 2024-06-26

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review london-fix-reversal-macharia-2026 --match yes` (or `--match no --note "..."`)

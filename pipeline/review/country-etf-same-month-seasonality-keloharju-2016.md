# Country Index Same-Calendar-Month Seasonality (Long-Short) (`country-etf-same-month-seasonality-keloharju-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Return Seasonalities (Matti Keloharju, Juhani T. Linnainmaa, Peter Mikael Nyberg, 2016). https://doi.org/10.1111/jofi.12398
- Found by: openalex (`doi:10.1111/jofi.12398#country-etf-same-month-seasonality`); text used: full text (https://www.nber.org/papers/w20815.pdf), read in memory, references and proofs removed (6,511 characters)
- One of several strategies in this paper: Country ETF same-month seasonality: Each month, rank country equity ETFs (EWJ, EWG, EWU, EWQ, EWA, EWC, etc.) by average past same-calendar-month return, long top third and short bottom third, monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms and tests its own long-short portfolio on 15 MSCI country indexes sorted by historical same-calendar-month returns. US-listed country ETFs cover all 15 markets with daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.4.3, Seasonalities in other asset classes); our own choice: The ETF chosen to stand for each country index.
- Rule 2: found in the paper (Section 5.4.3, Seasonalities in other asset classes)
- Rule 3: found in the paper (Section 4.1 (procedure used throughout the study)); our own choice: The 20-year window is stated for stocks and portfolios, not restated for country indexes.
- Rule 4: found in the paper (Table 8 caption); our own choice: Equal weights within each leg and 100% of NAV per leg.
- Rule 5: found in the paper (Table 8 caption); our own choice: Execution at the next session's close and the minimum of six eligible countries.

## Notes from extraction to coding
Month-end price = last available adjusted close in each calendar month; the decision date's close is the current month's value. Do not count a return for January 2015, which has no prior month-end. With data from 2015-01 the first eligible decision is the end of January 2020 (60 returns, February 2015 to January 2020), held in February 2020. The 'coming month' is the calendar month after the decision date's month; use only that calendar month's returns from the 20 years before the holding year. The demeaning uses every ETF with a return in that month. Break ties in the ranking by the order of the instrument list so the result is deterministic. Request the full available history (expanding window, capped at 240 months).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-etf-same-month-seasonality-keloharju-2016 --match yes` (or `--match no --note "..."`)

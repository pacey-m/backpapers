# Cash Flow Recovery: Deep Losers vs SPY with Positive Free Cash Flow (`cash-flow-recovery-minchev-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: The Cash Flow Recovery Strategy: Exploiting Investment Asymmetry Through Deep Relative Price Dislocations and Positive Free Cash Flow (Teodor Minchev, 2026). https://doi.org/10.5281/zenodo.25447973
- Found by: openalex (`doi:10.5281/zenodo.25447973`); text used: full text (https://zenodo.org/records/25447974/files/Cash_Flow_Recovery_Strategy_v1.0.pdf), read in memory, references and proofs removed (1,808 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a clear stock rule (12-month return at least 40 points behind SPY, positive trailing free cash flow, 20 deepest names held 36 months), and it can be computed from S&P 500 prices and filed accounts. The market is the paper's own (US large and mid caps), covered in part by the S&P 500.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.0, annual return: 0.389, annual vol: None
- Where: Section 4, p. 3: Sharpe 1.00 for the selected C configuration (20 stocks, 36 months, positive TTM FCF). The 38.9% is the compound annual rate of the median 36-month cohort return of 168.2% (Table 2), not a realized annual return. Survivor-based Russell 1000 sample, configuration chosen after seeing the results.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6, Signal date and universe, p. 5); our own choice: S&P 500 instead of Russell 1000; dollar-volume rule for choosing the primary share line
- Rule 2: found in the paper (Section 2, p. 2); our own choice: June and December as the formation months
- Rule 3: found in the paper (Section 2, p. 2)
- Rule 4: found in the paper (Section 6, Return and FCF conventions, p. 5); our own choice: SIC 6000-6499 as the inapplicable companies; capitalized software left out
- Rule 5: found in the paper (Section 6, Deterministic entry, p. 5); our own choice: ticker as the stable identifier
- Rule 6: found in the paper (Section 6, after Table 4, p. 5); our own choice: six overlapping cohorts funded by the expiring cohort
- Rule 7: found in the paper (Section 7, Holding policy, p. 6)

## Notes from extraction to coding
Quarterly cash-flow figures may be reported year-to-date, and the fourth quarter may only exist within the annual filing. Build true trailing twelve months, either from derived standalone quarters or as latest fiscal year + current year-to-date - prior year-to-date, using only filings made before the decision date. If the latest filing is an annual report, its full-year figure is the trailing value. If capex is missing, the stock is ineligible (do not assume zero).

Cohort bookkeeping: each cohort stores its dollar (NAV-fraction) allocation per stock, its cash and its formation date. The entry price is the adjusted close of the first session after the formation date. Measure drift with ratios of adjusted closes from the current history (do not store raw price levels if the series can be re-adjusted). On a formation date, value every cohort, set NAV = sum of all cohort values plus unallocated cash, and return weights = stock value / NAV. This leaves surviving cohorts' positions unchanged.

A held stock that is absent from the current member columns, or has stopped trading, goes to its cohort's cash at its last known value.

The first formation is the first June or December month-end from which the backtest can trade (December 2017 if possible). A formation with no qualifying stock still uses its slot and stays entirely in cash. The number of qualifiers will often be small or zero in calm markets, so much cash is expected.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cash-flow-recovery-minchev-2026 --match yes` (or `--match no --note "..."`)

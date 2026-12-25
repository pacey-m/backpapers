# Dollar and Inflation Regime Timing on Commodity Sectors (`commodity-sector-regimes-suvak-2025`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Mining Gold for Regimes (Colin Suvak, Matthew Johnson, Vineer Bhansali, Linda Chang, Jeremie Holdom, 2025). https://doi.org/10.3905/jai.2025.1.242
- Found by: openalex (`doi:10.3905/jai.2025.1.242#regime-timing-on-non-precious-commodity-sectors`); text used: abstract only (no open full text)
- One of several strategies in this paper: Regime timing on non-precious commodity sectors: Apply the same month-end dollar-regime and inflation-regime rules (correlations with UUP and DBC, 10-month averages of UUP and TIP/IEF) to DBE (energy), DBB (base metals) and DBA (agriculture). Each gets a one-third slice that is held when either regime is active for it and is otherwise in cash.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The dollar-regime and inflation-regime timing rule can be computed from daily ETF prices. Applying it to energy, base metals and agriculture uses different instruments from the gold entry, although only the abstract is available and the rule details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end series by grouping the daily history by calendar month and taking the last value; the decision date is the current month's last value. Compute TIP/IEF on daily closes, then sample it at month-ends. Compute returns on rows where the ETF and the signal series both have prices. Comparisons are strict, so equality means the condition is not met. Return weights for the three traded ETFs, with the signal tickers at 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-sector-regimes-suvak-2025 --match yes` (or `--match no --note "..."`)

# Business-Cycle Regime Timing of Equity, Credit and Term Premia (`macro-regime-taa-delongis-2023`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Practical Applications of Tactical Asset Allocation, Risk Premia, and the Business Cycle: A Macro Regime Approach (Alessio de Longis, Dianne Ellis, 2023). https://doi.org/10.3905/pa.2023.pa556
- Found by: openalex (`doi:10.3905/pa.2023.pa556`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The method times equity, credit and term premia from business-cycle regimes. Global risk appetite can be measured from ETF prices, and the leading-indicator input can be roughly proxied by cyclical-versus-defensive price ratios. Only the abstract is available, so the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end sessions are the last session of each calendar month in the history window; the current date is the 24th value. Compute returns on rows where all seven risk-appetite ETFs have prices. If there are fewer than 24 month-ends or fewer than 253 daily prices for any signal ETF, return all-zero weights. The weights are reset to target at every month-end, even if the phase is unchanged.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macro-regime-taa-delongis-2023 --match yes` (or `--match no --note "..."`)

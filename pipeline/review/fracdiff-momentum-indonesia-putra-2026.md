# Fractionally Differenced Momentum Timing on Indonesian Equities (`fracdiff-momentum-indonesia-putra-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Endogenous Signal Extraction, Fractional Differencing, and Ensemble Machine Learning for Cross-Asset Expected Return Forecasting (Cevin Andreas Niti Putra, 2026). https://doi.org/10.2139/ssrn.7796963
- Found by: ssrn (`doi:10.2139/ssrn.7796963`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core idea (fractionally differenced prices feeding a 63-day return forecast for Indonesian equities) can be approximated with daily closes of an Indonesia ETF. The Investdata data and the 66-feature RF/GB ensemble are replaced by a simple rule, so this is a loose, low-confidence proxy built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
EIDO history is long enough (2010 onward). If the history is shorter than the fracdiff window plus 252 sessions, stay in cash. The fracdiff weights are truncated at 1e-4, so the window is long (hundreds of terms at d=0.4); if it exceeds the available history, cap the window at 400 terms.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fracdiff-momentum-indonesia-putra-2026 --match yes` (or `--match no --note "..."`)

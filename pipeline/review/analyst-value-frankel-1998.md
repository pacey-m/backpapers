# Analyst-Based Intrinsic Value to Price (V/P) (`analyst-value-frankel-1998`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Accounting valuation, market expectation, and cross-sectional stock returns (Richard M. Frankel, Charles M.C. Lee, 1998). https://doi.org/10.1016/s0165-4101(98)00026-3
- Found by: openalex (`doi:10.1016/s0165-4101(98)00026-3`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0165410198000263/pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The core signal is an analyst-based intrinsic value divided by price, which needs I/B/E/S consensus earnings forecasts and firms' book values. Daily prices cannot stand in for either, even approximately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review analyst-value-frankel-1998 --match yes` (or `--match no --note "..."`)

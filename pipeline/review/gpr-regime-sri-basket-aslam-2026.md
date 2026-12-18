# Equal-Weight SRI Basket Held in Elevated Geopolitical-Stress Regimes (`gpr-regime-sri-basket-aslam-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Socially Responsible Investment Indices and Geopolitical Risk: Quantile Time‐Frequency Connectedness and Conditional Performance (Adnan Aslam, Mohammad Khaleq Newaz, 2026). https://doi.org/10.1002/bse.71924
- Found by: openalex (`doi:10.1002/bse.71924`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/bse.71924)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract suggests a regime-conditional rule: hold an equal-weight SRI basket when geopolitical stress is elevated. The GPR index is not on Yahoo, so a VIX-based stress proxy stands in; this is a loose, low-confidence implementation from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Percentile = fraction of the previous (up to 500) values of the 10-day VIX average that are <= the current value. State (in/out) persists between decisions; the initial state is out. Rebalance daily.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gpr-regime-sri-basket-aslam-2026 --match yes` (or `--match no --note "..."`)

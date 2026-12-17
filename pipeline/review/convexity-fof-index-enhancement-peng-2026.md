# Convexity-Based Alpha-Source Allocation in Index Enhancement FOFs (`convexity-fof-index-enhancement-peng-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Convexity as a Predictor of Stress Protection in Factor-Crowded Index Enhancement Portfolios: A Monte Carlo Backtesting Study (WEI PENG, 2026). https://doi.org/10.2139/ssrn.7783298
- Found by: ssrn (`doi:10.2139/ssrn.7783298`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy allocates a Fund-of-Funds across 100 Chinese index enhancement funds using Wind weekly NAV data, identifying alpha source by Treynor-Mazuy convexity and cross-frequency R². The fund NAVs are proprietary, and there is no free Yahoo-priced proxy for the paper's core fund-selection idea.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review convexity-fof-index-enhancement-peng-2026 --match yes` (or `--match no --note "..."`)

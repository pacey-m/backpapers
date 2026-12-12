# Equity Market Timing with Cyclical Valuation Uncertainty (`cyclical-ep-uncertainty-timing-yu-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: Cyclical Valuation Uncertainty (Deshui Yu, Li Chen, Mingtao Zhou, 2026). https://doi.org/10.2139/ssrn.7730286
- Found by: ssrn (`doi:10.2139/ssrn.7730286`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The predictor is the conditional variance of the detrended aggregate earnings-price ratio, which needs index-level earnings data. Yahoo daily prices do not provide that series, and a price-only substitute would turn the test into a different volatility-timing rule.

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
      `python -m pipeline review cyclical-ep-uncertainty-timing-yu-2026 --match yes` (or `--match no --note "..."`)

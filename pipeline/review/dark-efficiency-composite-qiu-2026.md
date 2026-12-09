# FPMM Dark-Efficiency Composite on S&P 100 Stocks (`dark-efficiency-composite-qiu-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Microstructure Invariance and Algorithmic Order Flow: Intraday VWAP Work Efficiency and Dark Pool Decomposition (Kevin Z. Qiu, 2026). https://doi.org/10.2139/ssrn.7686658
- Found by: ssrn (`doi:10.2139/ssrn.7686658`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The headline Dark-Efficiency Composite is built on off-exchange FINRA TRF prints, algorithmic block-burst detection and MOC auction imbalances. None of these can be rebuilt from free price or bar data. Only the abstract is available, so the formulas for the VWAP-efficiency and CLV components are unknown, and a price-only proxy would not test the paper's core dark-flow idea.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.08, annual return: None, annual vol: None
- Where: Abstract: out-of-sample net Sharpe ratio of 1.08 (Newey-West t = 2.92, max drawdown -15.6%) for the FPMM Dark-Efficiency Composite strategy. Next-open execution, hysteresis holding, net of costs, S&P 100, 2020-2026.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dark-efficiency-composite-qiu-2026 --match yes` (or `--match no --note "..."`)

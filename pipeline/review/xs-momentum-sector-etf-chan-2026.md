# Top-3 Cross-Sectional Momentum on Sector SPDR ETFs (`xs-momentum-sector-etf-chan-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: QuantCortex: Auditing Financial ML Backtests with Evaluation Contracts and Executable Checks (Jimmy Chan, Kevin Lee, 2026). https://arxiv.org/abs/2611.39297
- Found by: arxiv (`arxiv:2611.39297`); text used: arXiv HTML (https://arxiv.org/html/2611.39297)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly about backtest accounting, but it specifies simple price-only ETF rules in full: time-series momentum, cross-sectional momentum, short-term reversal and gradient boosting on sector and country ETFs. The best-performing one, top-3 cross-sectional momentum on the nine Select Sector SPDRs, can be computed from daily adjusted closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.596, annual return: 0.1304, annual vol: None
- Where: Table 3 (baseline, United States sectors, cross-sectional momentum) gives a Sharpe of 0.596 relative to SHV, after 13 bps costs. Table 7 gives a CAGR of 13.04% (used as annual_return) and an annualized arithmetic mean of 14.19%, both for 2018-2025. No volatility is reported.

## Notes from extraction to coding
Use session counts, not calendar months: score = close.iloc[-1-21] / close.iloc[-1-252] - 1, where iloc[-1] is the decision date. Sort by (-score, ticker) for deterministic tie-breaking. All nine ETFs have traded since 1998, so warm-up is not an issue after the first ~253 sessions. Return the full weight vector at every month-end, including zeros for unselected ETFs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review xs-momentum-sector-etf-chan-2026 --match yes` (or `--match no --note "..."`)

# Short-Term Idiosyncratic Momentum (SIMOM) as the Twin of the Low-IVOL Anomaly (`simom-ivol-twin-eom-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Twin Anomalies in the Stock Markets: Idiosyncratic Volatility and Short-term Idiosyncratic Momentum (Cheoljun Eom, 2026). https://doi.org/10.2139/ssrn.7689878
- Found by: ssrn (`doi:10.2139/ssrn.7689878`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. SIMOM, the compounded daily residual return over the previous month, can be computed from daily prices of S&P 500 members using SPY as the market factor. The winner-minus-loser sort can then be traded monthly. Only the abstract is available, so the details are standard assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple returns from adjusted closes. Align stock and SPY returns on the same 21 sessions. Skip any stock with NaN in the window, and also skip stocks with zero variance. Because OLS residuals with an intercept sum to zero, SIMOM is driven by residual dispersion. That is intended, so do not demean or rescale further. Break ties in the ranking deterministically, for example by ticker. If fewer than 20 valid stocks remain, return all-zero weights. Before the first month-end with 22 sessions of history, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review simom-ivol-twin-eom-2026 --match yes` (or `--match no --note "..."`)

# Volatility-Regime Switch Between Momentum and Short-Term Reversal (`vol-regime-mom-rev-agarwal-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Momentum vs Mean-Reversion Across Volatility Regimes: Evidence from Nifty 50 Stocks, 2010-2025 (Yashvasin Agarwal, 2026). https://doi.org/10.2139/ssrn.7704338
- Found by: ssrn (`doi:10.2139/ssrn.7704338`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core idea (switch between 12-1 month cross-sectional momentum and 1-week reversal depending on a real-time market volatility state) uses only daily prices, so it can be tested on point-in-time S&P 500 members as a proxy for Nifty 50 stocks. Only the abstract is available, so every detail below is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
History needed: at least 253 sessions for momentum and 252+21 sessions for the SPY volatility median, so about 275 sessions in total; return no weights until that history is available. Use numpy/pandas std with ddof=1. Decile size is max(1, floor(N/10)) on each side. Drop stocks with NaN signals before ranking. Break ties by ticker order to keep results deterministic. If fewer than 20 valid stocks remain, return all-zero weights. SPY weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vol-regime-mom-rev-agarwal-2026 --match yes` (or `--match no --note "..."`)

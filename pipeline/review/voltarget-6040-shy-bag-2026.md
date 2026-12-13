# 8% Volatility-Targeted 60/40 with Short-Treasury Reserve (`voltarget-6040-shy-bag-2026`)

- Outcome: **published** on 2026-12-13 (AI-generated, unverified)
- Paper: Behavioral Risk Management: Why Investors Abandon Sound Drawdown Rules at the Worst Possible Time (Rakesh Bag, 2026). https://doi.org/10.5281/zenodo.25087475
- Found by: openalex (`doi:10.5281/zenodo.25087475`); text used: open-access PDF (https://zenodo.org/records/25087476/files/Behavioral_Risk_Management_Drawdown_Rules.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly about behavioural governance, but its empirical section runs a concrete rule: a monthly, causal 8% volatility-targeted 60/40 SPY/IEF portfolio with the leftover weight in SHY. That rule can be tested with daily ETF closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.0729, annual vol: None
- Where: Section 4.4: over January 2008 to November 2026 (gross of fees), the 8% volatility-targeted 60/40 earned a 7.29% CAGR with a 16.20% maximum drawdown, versus 8.23% and 30.79% for the unhedged 60/40. No Sharpe ratio or volatility is reported.

## Notes from extraction to coding
Use the last 64 closes of SPY and IEF to get 63 daily returns. If realised volatility is zero or NaN (insufficient history), set s = 1. The weights always sum to 1. Rebalance only on month-end sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review voltarget-6040-shy-bag-2026 --match yes` (or `--match no --note "..."`)

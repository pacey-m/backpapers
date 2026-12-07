# Monthly Short-Term Reversal on Country ETFs (`country-etf-reversal-chan-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: QuantCortex: Auditing Financial ML Backtests with Evaluation Contracts and Executable Checks (Jimmy Chan, Kevin Lee, 2026). https://arxiv.org/abs/2611.39297
- Found by: arxiv (`arxiv:2611.39297#short-term-reversal-on-country-etfs`); text used: arXiv HTML (https://arxiv.org/html/2611.39297)
- One of several strategies in this paper: Short-term reversal on country ETFs: Each month, buy up to three of the country ETFs EWA, EWC, EWG, EWH, EWJ, EWL, EWP, EWQ, EWS, EWU with the lowest strictly negative 5-session returns, 1/3 each without renormalising; the rest stays in cash. Monthly rebalance.
- Model: claude-opus-5-5
- Decision: replicate. The short-term reversal rule on ten iShares country ETFs is fully specified and needs only daily adjusted closes, which the engine has from well before 2016. The main entry is a cross-sectional momentum rule on sector ETFs, so this entry adds a different signal (5-day reversal), a different universe (country funds) and a shorter signal horizon.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.197, annual return: 0.0603, annual vol: None
- Where: Table 3 (baseline Sharpe relative to SHV, 0.197) and Appendix D Table 7 (annualized arithmetic mean return 6.03%) for 'Country equities, Short-term reversal', 2018-01-02 to 2025-12-31, net of the 13 bps charge, with cash earning SHV returns and execution at the first close after the monthly decision.

## Notes from extraction to coding
Use the 5-session return close[t]/close[t-5]-1 based on row positions in the price window (the decision date is the last row). Strictly negative means < 0; a return of exactly 0 does not qualify. Use a stable sort on (return, ticker) so ties go to the alphabetically earlier ticker. Return the full weight vector each month, with zeros for unselected ETFs. If no ETF qualifies, return all zeros (100% cash). If fewer than 6 rows of history exist at the first decision, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-etf-reversal-chan-2026 --match yes` (or `--match no --note "..."`)

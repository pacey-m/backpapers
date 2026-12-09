# One-Month Short-Term Reversal on S&P 500 Members (Decile Long-Short) (`str-reversal-sp500-eom-2026`)

- Outcome: **failed** on 2026-12-09 (AI-generated, unverified)
- Paper: Cross-Sectional Momentum and Idiosyncratic Momentum: Different Portfolios, Same Phenomenon (Cheoljun Eom, 2026). https://doi.org/10.2139/ssrn.7766358
- Found by: ssrn (`doi:10.2139/ssrn.7766358#short-term-reversal-r-1-1`); text used: abstract only (no open full text)
- One of several strategies in this paper: Short-term reversal R(-1,-1): Each month-end, rank S&P 500 members by their previous-month return (total, or residual against SPY), buy the bottom decile and short the top decile in equal weights, and hold for one month.
- Model: claude-opus-5-5
- Decision: replicate. The one-month return R(-1,-1) only needs daily closing prices, so a decile short-term reversal sort on point-in-time S&P 500 members can be built directly. It is a different signal and horizon from the main 12-month residual momentum entry, so its returns should behave differently.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find the previous month's last session from the price index: the last date whose month differs from the decision date's month. Use only stocks that are members on the decision date and have non-NaN closes on both dates. Decile count n = max(1, floor(N_eligible / 10)). Break ties deterministically by ticker order. If fewer than 20 stocks are eligible, or no previous month-end is available (the first decision), return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review str-reversal-sp500-eom-2026 --match yes` (or `--match no --note "..."`)

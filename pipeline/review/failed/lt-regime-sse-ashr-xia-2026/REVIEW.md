# Lunde–Timmermann Bull/Bear Switch on Chinese A-Shares (`lt-regime-sse-ashr-xia-2026`)

- Outcome: **failed** on 2026-12-11 (AI-generated, unverified)
- Paper: Systematic identification of bear and bull markets for trading strategy design (Yifan Xia, 2026). https://doi.org/10.54254/3049-5768/2026.39743
- Found by: openalex (`doi:10.54254/3049-5768/2026.39743`); text used: open-access PDF (https://jfba.ewapub.com/article/view/39743.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The core signal is a Lunde–Timmermann bull/bear regime filter on the daily Shanghai Composite. It can be computed from the Yahoo index series 000001.SS, which is used as a signal only. Chinese active mutual funds are not available, so the strategy switches a China A-share ETF (ASHR) between being held and cash.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.8, annual return: None, annual vol: None
- Where: Table 10 (out-of-sample Jan 2023-Nov 2025, gross of costs), cell lambda1=0.20, lambda2=0.25: regime switch between an equal-weighted active-fund portfolio and cash, using the L-T filter on the SSE Composite.

## Notes from extraction to coding
Use 000001.SS only as a signal (weight always 0). Forward-fill index closes onto the session calendar and drop leading NaNs before running the recursion. If fewer than 2 valid index closes are available, return weight 0 for ASHR. Implement the recursion as a simple loop over the closes. The state at the last row (the decision date) determines the target. With D rebalancing, return 'no change' when the target ASHR weight is unchanged from the current holding. ASHR has traded since Nov 2013, so the full backtest from 2018 is available.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: 000001.SS: missing prices on 6 sessions, first 2020-01-31

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lt-regime-sse-ashr-xia-2026 --match yes` (or `--match no --note "..."`)

# Lunde-Timmermann Bull/Bear Regime Switching on China A-Shares (`lt-regime-china-xia-2026`)

- Outcome: **failed** on 2026-12-04 (AI-generated, unverified)
- Paper: Systematic identification of bear and bull markets for trading strategy design (Yifan Xia, 2026). https://doi.org/10.54254/3049-5768/2026.39743
- Found by: openalex (`doi:10.54254/3049-5768/2026.39743`); text used: open-access PDF (https://jfba.ewapub.com/article/view/39743.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The core signal, a Lunde-Timmermann bull/bear filter on the SSE Composite Index, needs only daily index closes, which Yahoo provides as 000001.SS. The traded portfolio of Chinese active mutual funds is not available, so a US-listed China A-share ETF (ASHR) stands in for it, and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.8, annual return: None, annual vol: None
- Where: Table 10 (out-of-sample, January 2023 to November 2025, gross of costs), cell lambda1=0.20, lambda2=0.25: annualized Sharpe ratio of the active-fund/cash regime-switching strategy with parameters chosen on the 2016-2022 training sample.

## Notes from extraction to coding
Align 000001.SS to the engine's NYSE session index: forward-fill, and drop leading NaNs before running the filter. Run the filter over the full window on every call. The state is path-dependent, so iterate in a simple loop; do not vectorise in a way that changes the logic. On each session, update the running extreme before testing the threshold, and set the new extreme to the current close when the state switches. If 000001.SS has no valid data on a decision date (for example the whole window is NaN), return 0 weight in ASHR. Return the full target weights every day, since turnover only happens on regime switches. 000001.SS weight is always 0.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: 000001.SS: missing prices on 6 sessions, first 2020-01-31

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lt-regime-china-xia-2026 --match yes` (or `--match no --note "..."`)

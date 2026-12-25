# Spin-off Stocks Hedged with Mid-Caps (`spinoff-cusatis-1993`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Restructuring through spinoffs (Patrick J. Cusatis, James A. Miles, J. Randall Woolridge, 1993). https://doi.org/10.1016/0304-405x(93)90009-z
- Found by: openalex (`doi:10.1016/0304-405x(93)90009-z`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's idea, that spun-off companies earn abnormal returns for up to about three years, can be tested with a long-running US spin-off ETF hedged against a mid-cap index ETF. Daily prices alone cannot reliably identify individual spin-off events.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights {CSD: +1.0, MDY: -1.0} at each month-end. No lookback is needed. The first decision is the first month-end in the backtest.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review spinoff-cusatis-1993 --match yes` (or `--match no --note "..."`)

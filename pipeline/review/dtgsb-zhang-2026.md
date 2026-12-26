# Drawdown-Scaled Trend-Gated Four-Asset Budget (`dtgsb-zhang-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Systematic risk control under realistic frictions in multi-asset allocation (Xufeng Zhang, Han Li, Jiawei Liao, 2026). https://doi.org/10.1108/jdqs-07-2026-0055
- Found by: openalex (`doi:10.1108/jdqs-07-2026-0055`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a trend-gated, drawdown-scaled allocation over four assets, which can be computed from daily ETF closes. The exact assets, trend filter and scaling function are not given, so they are filled with standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available session of each calendar month in the history passed in; the decision date is the latest one. Drop or forward-fill any missing daily prices before computing. The 22 month-end requirement comes from 10 months for the gate at m0 plus 12 further months. The first weight comparison is strict (close > average). The multiplier can be written as s = 1 - 0.5 * clip((DD - 0.05) / 0.05, 0, 1). Weights held during a reference month are fixed at the month start, and V drifts buy-and-hold within the month, with cash returning zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dtgsb-zhang-2026 --match yes` (or `--match no --note "..."`)

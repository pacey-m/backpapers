# High-Volatility Regime Lag-1 Reversal on the S&P 500 (`highvol-lag1-reversal-spy-hong-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: COVID-19 and instability of stock market performance: evidence from the U.S. (Hui Hong, Zhicun Bian, Chien‐Chiang Lee, 2021). https://doi.org/10.1186/s40854-021-00229-1
- Found by: openalex (`doi:10.1186/s40854-021-00229-1`); text used: open-access PDF (https://jfin-swufe.springeropen.com/counter/pdf/10.1186/s40854-021-00229-1), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an econometric break study, but its fitted return model (next-day index return on the lagged default spread and lagged return, with a strongly negative lag coefficient that grows in the crisis regime) implies a tradable daily reversal rule on SPY, active mainly in high-volatility regimes. The default-spread input is not on Yahoo, so I use the lagged-return term only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY history needs about 370 sessions for the 250-day vol median plus the 20-day vol; return 0 weight until then. Use simple returns. If the regression slope is NaN or the window is incomplete, hold 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review highvol-lag1-reversal-spy-hong-2021 --match yes` (or `--match no --note "..."`)

# Equity Market Timing with the Dow's Distance to Its 52-Week High (`dji-52wk-high-timing-lyu-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Return predictability subject to predictor bounds (Junliang Lyu, Yundong Tu, 2026). https://doi.org/10.1080/07474938.2026.2754391
- Found by: openalex (`doi:10.1080/07474938.2026.2754391`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly about econometric inference, but its application finds that the Dow Jones index's nearness to its 52-week high predicts the US equity premium. That signal can be built from daily prices alone and turned into a market-timing rule. Only the abstract is available, so the trading rule is our own construction.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the closes in the history window only, with SPY and ^DJI aligned on common sessions. Drop any rows with NaN before building the regression. Estimation sample: index positions i with i >= 251 (so the 252-session rolling max is defined) and i + 21 <= last index. Then y_i = SPY[i+21]/SPY[i] - 1 and x_i = DJI[i] / max(DJI[i-251..i]). Use the numpy lstsq function with a constant column. x_today uses the last row of the window. If x has zero variance or the fit fails, hold 100% SPY. Weights: {'SPY': 1.0 or 0.0, '^DJI': 0.0}.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dji-52wk-high-timing-lyu-2026 --match yes` (or `--match no --note "..."`)

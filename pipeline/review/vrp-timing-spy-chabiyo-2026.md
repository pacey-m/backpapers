# Variance Risk Premium Timing of the S&P 500 (`vrp-timing-spy-chabiyo-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Timing versus Hedging: Conditioning Information in Entropy Bounds (Fousseni Chabi-Yo, Jintao Du, Yan Liu, Zhaowei Zhang, 2026). https://doi.org/10.2139/ssrn.7798319
- Found by: ssrn (`doi:10.2139/ssrn.7798319`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says the variance risk premium predicts equity returns, so we test a simple timing rule on that predictor using the VIX and realized variance from daily prices. The paper's entropy-bound and option-based machinery is not replicated.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision; weights are SPY 1 or 0, ^VIX always 0. Build the daily VRP series from aligned VIX and SPY dates (inner join). The median uses the last 252 daily VRP values including today. Trading happens at the next session's close as per the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vrp-timing-spy-chabiyo-2026 --match yes` (or `--match no --note "..."`)

# Buying the Dip on SPY with Connors RSI(2) (`rsi2-dip-buy-spy-klimsa-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Buying the Dip versus Holding and Trend Following: Evidence from the S&P 500, 1999-2026 (Jan Klimša, 2026). https://doi.org/10.2139/ssrn.7813878
- Found by: ssrn (`doi:10.2139/ssrn.7813878`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes nine dip-buying rules and two trend rules on SPY, all computable from daily closes (VIX only as a signal). I implement the Connors RSI(2) dip-buy rule as the main entry, since it is an active, mostly-flat rule, and list other candidates separately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track the position state from the engine's entry info. Warm up the RSI over the whole available window, since Wilder smoothing is recursive. With no position and RSI between 10 and 70, return no change or weight 0. If RSI is NaN, stay flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rsi2-dip-buy-spy-klimsa-2026 --match yes` (or `--match no --note "..."`)

# Yield-Curve Slope Duration Timing (US Treasuries) (`slope-duration-timing-dec-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Can the yield curve be read at face value? Expectations hypothesis tests in Poland, the US and the euro area (Marcin Dec, 2026). https://doi.org/10.1016/j.iref.2026.106055
- Found by: openalex (`doi:10.1016/j.iref.2026.106055`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly an econometric test of the expectations hypothesis, but it explicitly asks whether timing duration on the yield-curve slope can pay. That rule can be built from Yahoo yield indices (^TNX, ^IRX) and Treasury ETFs. The work is based on the abstract only, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Forward-fill missing ^TNX or ^IRX values; Yahoo has occasional gaps on bond-market holidays. If fewer than 500 valid spread observations are available, use all available valid observations, with a minimum of 250. Below that minimum, hold 100% SHY. Ensure the signal tickers always get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review slope-duration-timing-dec-2026 --match yes` (or `--match no --note "..."`)

# Crypto Momentum with Dead Zone and Two-Day Confirmation (`confirmed-crypto-tsmom-deadzone-pindza-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: Signal Confirmation and Whipsaw Losses in Cryptocurrency Momentum Strategies (Edson Pindza, 2026). https://doi.org/10.1007/s10690-026-09669-0
- Found by: openalex (`doi:10.1007/s10690-026-09669-0`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a long/cash cryptocurrency time-series momentum rule (30-day look-back) filtered by a dead zone and a two-day confirmation. It needs only daily crypto closes, so it can be tested with Yahoo crypto pairs. The threshold and weighting details are not given in the abstract and are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract reports a panel log-return Sharpe of 1.382 for the filtered rule after daily rebalancing costs (vs 1.243 unfiltered momentum, 0.562 equal-weight long). It is a log-return Sharpe, so it is left null pending verification.

## Notes from extraction to coding
Use the crypto calendar (every day is a session). The state machine must persist across daily calls. Reconstruct it deterministically by replaying the raw signals over the available history window, starting from cash at each asset's first eligible day, so results do not depend on call order. If sigma is 0 or NaN, treat the raw signal as 0. Drop assets with a missing close on the decision date: give them weight 0 and do not count them in N for that day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review confirmed-crypto-tsmom-deadzone-pindza-2026 --match yes` (or `--match no --note "..."`)

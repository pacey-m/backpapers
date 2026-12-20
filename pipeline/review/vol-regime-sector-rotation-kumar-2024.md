# Volatility-Regime Defensive/Cyclical Sector Rotation (`vol-regime-sector-rotation-kumar-2024`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: How Volatility Regimes Affect Sector Rotation Strategies (Kapil Kumar, 2024). https://ijtmh.com/index.php/ijtmh/article/view/171
- Found by: openalex (`title:how volatility regimes affect sector rotation strategies`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes rotating between defensive and cyclical sectors depending on the volatility regime. This can be implemented with sector ETFs and the VIX as a signal, using assumed thresholds.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
VIX is signal only, weight 0. Percentile rank = fraction of the trailing window of VIX closes (including today) that is <= today's value. The history window is about 700 sessions, so cap it at 500. If fewer than 250 observations exist, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vol-regime-sector-rotation-kumar-2024 --match yes` (or `--match no --note "..."`)

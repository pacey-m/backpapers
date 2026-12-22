# REIT Volatility Spillover Timing of a Stock-Bond-Commodity Mix (`reit-vol-spillover-timing-ngene-2023`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Transitory and permanent shock transmissions between real estate investment trusts and other assets: Evidence from time‐frequency decomposition and machine learning (Geoffrey M. Ngene, Jinghua Wang, 2023). https://doi.org/10.1111/acfi.13154
- Found by: openalex (`doi:10.1111/acfi.13154`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a connectedness study with no explicit trading rule. Its finding that REIT volatility spills over slowly to stocks, bonds and commodities suggests a testable timing rule: use REIT volatility as a risk signal for a multi-asset portfolio. This is a loose, low-confidence proxy built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily log returns of VNQ. The window of 252 volatility values needs about 273 sessions of history; if there is not enough history, hold cash. Weights sum to 1 in risk-on and 0 in risk-off.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review reit-vol-spillover-timing-ngene-2023 --match yes` (or `--match no --note "..."`)

# Cross-Asset Futures Carry Long-Short (`xasset-futures-carry-ls-browne-2023`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Timing and Sizing Skills of Systematic Strategies across Time and Economic Regimes (Sid Browne, Andreas Farmakas, Spyros Mesomeris, 2023). https://doi.org/10.3905/jpm.2023.1.505
- Found by: openalex (`doi:10.3905/jpm.2023.1.505`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available and it studies the timing and sizing profiles of generic systematic strategies by macro regime, not one rule. The closest testable idea is a cross-asset futures carry strategy, one of the standard strategies in that kind of analysis. It is built from the roll yield the engine provides, with every detail assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's roll-yield field for each root's front contract. Skip markets with missing yield on the decision date. Rank ties by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review xasset-futures-carry-ls-browne-2023 --match yes` (or `--match no --note "..."`)

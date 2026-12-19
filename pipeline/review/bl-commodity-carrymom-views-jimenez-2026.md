# Black–Litterman Commodity Futures with Carry and Momentum Views (`bl-commodity-carrymom-views-jimenez-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Machine-Learning Views, Geopolitical Risk and Black–Litterman Allocation in Commodity Futures (Ana Lorena Jiménez Preciado, Ambrosio Ortiz-Ramírez, Josué Alan Cantú-Esquivel, 2026). https://doi.org/10.20944/preprints202612.1761.v1
- Found by: openalex (`doi:10.20944/preprints202612.1761.v1`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but its core idea, Black–Litterman allocation across 15 commodity futures with return views built from carry, momentum, volatility and value signals over an inverse-volatility prior, can be approximated with CME futures prices and roll yields. The XGBoost views and geopolitical-risk inputs are replaced by a simple rule-based score.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use futures returns from the back-adjusted series and the provided roll-yield field. Drop assets with fewer than 300 sessions of history from the cross-section. Use pinv for the matrix inverse, and add a small ridge (1e-8 * identity) to Sigma if it is singular.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bl-commodity-carrymom-views-jimenez-2026 --match yes` (or `--match no --note "..."`)

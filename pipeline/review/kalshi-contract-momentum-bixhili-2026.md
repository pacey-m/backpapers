# Momentum Rule on Kalshi Event Contracts (Revisited) (`kalshi-contract-momentum-bixhili-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: The Efficiency Trap, Revisited: Return Units, Settlement Outcomes, and the Absence of a Repeatable Edge in 420 Kalshi Contracts (Cristina Bixhili, 2026). https://doi.org/10.5281/zenodo.24636251
- Found by: openalex (`doi:10.5281/zenodo.24636251`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper tests momentum and mean-reversion rules on Kalshi event contracts. Their prices and settlement outcomes come from a prediction-market platform and are not on Yahoo Finance or any other free daily price source the engine supports. No ETF, currency or index proxy carries the same event-contract payoff.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review kalshi-contract-momentum-bixhili-2026 --match yes` (or `--match no --note "..."`)

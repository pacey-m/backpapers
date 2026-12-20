# Contract-level Efficiency in Kalshi Prediction Markets (`kalshi-contract-efficiency-bixhili-2026`)

- Outcome: **not_replicable** on 2026-12-20 (AI-generated, unverified)
- Paper: Contract-level Informational Efficiency in Prediction Markets: Measurable Ex Post, Not Predictable Ex Ante (Cristina Bixhili, 2026). https://doi.org/10.2139/ssrn.7673098
- Found by: ssrn (`doi:10.2139/ssrn.7673098`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper studies Kalshi prediction-market contracts, and its core data (contract prices and resolutions) is not available as Yahoo daily prices. Its main findings are that naive strategies fail and that efficiency cannot be predicted ex ante, so no tradable rule can be derived from free price series.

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
      `python -m pipeline review kalshi-contract-efficiency-bixhili-2026 --match yes` (or `--match no --note "..."`)

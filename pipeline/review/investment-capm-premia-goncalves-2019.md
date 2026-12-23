# Investment CAPM Predicted Returns with Working Capital (Factor Premia Model) (`investment-capm-premia-goncalves-2019`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Aggregation, Capital Heterogeneity, and the Investment CAPM (Andrei Salem Gonçalves, Xue Chen, Lu Zhang, 2019). https://doi.org/10.1093/rfs/hhz091
- Found by: openalex (`doi:10.1093/rfs/hhz091`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an asset-pricing model test, not a trading rule. Its core object is firm-level investment-CAPM predicted returns built from accounting data (investment, profitability, working capital, capital stocks, leverage), which free daily prices cannot supply. Only the momentum premium could be built from prices, and that is a generic factor already covered elsewhere in the library, not this paper's contribution.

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
      `python -m pipeline review investment-capm-premia-goncalves-2019 --match yes` (or `--match no --note "..."`)

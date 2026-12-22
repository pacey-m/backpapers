# Disagreement-Driven Correlation and Volatility Risk Premium Trading (`disagreement-correlation-premium-buraschi-2014`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: When Uncertainty Blows in the Orchard: Comovement and Equilibrium Volatility Risk Premia (Andrea Buraschi, Fabio Trojani, Andrea Vedolin, 2014). https://doi.org/10.1111/jofi.12095
- Found by: openalex (`doi:10.1111/jofi.12095`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategies trade index and single-stock option volatility and correlation (dispersion and variance-swap style positions), with signals built from survey-based belief disagreement and option-implied smiles and correlations. Free daily closing prices cannot supply any of this, and the library already covers the plain VIX-versus-realized-volatility timing rules that would be the only price-based substitute.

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
      `python -m pipeline review disagreement-correlation-premium-buraschi-2014 --match yes` (or `--match no --note "..."`)

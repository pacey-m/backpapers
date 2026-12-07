# SOUL-E CyAura One-Day-Ahead Ranking of Stocks and Crypto (`soule-cyaura-ranking-vargas-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: SOUL-E (Self-Optimizing Universal Learner – Engine): Preliminary Results Show Its Models Outperform Time-series Foundation Models and Gradient-Boosted Trees on Unseen Data in a Pre-Registered Comparison of One-Day-Ahead Stock and Cryptocurrency Ranking (Matheus J. T. Vargas, Yong Je Kwon, 2026). https://doi.org/10.2139/ssrn.7707318
- Found by: ssrn (`doi:10.2139/ssrn.7707318`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's strategy ranks 100 stocks and 50 crypto assets one day ahead with CyAura V0.2, a proprietary model produced by an automated machine-learning factory. Neither the model nor its architecture or training procedure is described in reproducible form, so the engine cannot compute the signal from price windows. Short-term reversal appears in the paper only as a benchmark, and the library already covers it.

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
      `python -m pipeline review soule-cyaura-ranking-vargas-2026 --match yes` (or `--match no --note "..."`)

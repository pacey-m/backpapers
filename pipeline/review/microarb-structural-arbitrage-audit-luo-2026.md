# MicroArb-Audit: Structural Parity Arbitrage under Strict Execution (`microarb-structural-arbitrage-audit-luo-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: MicroArb-Audit: Millisecond-Level Empirical Audit of Structural Arbitrage and Execution Decay Across Prediction and Derivatives Markets (Yinzhong Luo, 2026). https://doi.org/10.5281/zenodo.25487589
- Found by: openalex (`doi:10.5281/zenodo.25487589`); text used: full text (https://zenodo.org/records/25490551/files/MicroArb_Audit_Preprint.pdf), read in memory, references and proofs removed (1,398 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper audits six structural parity arbitrage trades whose signals and fills depend on millisecond order books, public trade prints, option quotes, prediction-market books and on-chain block states. Daily prices cannot compute any of them.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review microarb-structural-arbitrage-audit-luo-2026 --match yes` (or `--match no --note "..."`)

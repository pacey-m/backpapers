# Liquidity-Stratified Hierarchical Risk Parity with Macro-State Constraints (`liquidity-tier-hrp-jiang-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Liquidity Stratification Networks and State-Dependent Constraints for Robust High-Dimensional Portfolio Optimization (Lai Jiang, 2026). https://doi.org/10.2139/ssrn.7700678
- Found by: ssrn (`doi:10.2139/ssrn.7700678`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The core signal sorts assets into liquidity tiers using the Amihud illiquidity ratio and average daily volume, which both need trading volume, and it adds macroeconomic state signals. The engine's daily data has neither. Without them, only a plain hierarchical risk parity allocation would be left, which is a passive scheme and not the paper's idea.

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
      `python -m pipeline review liquidity-tier-hrp-jiang-2026 --match yes` (or `--match no --note "..."`)

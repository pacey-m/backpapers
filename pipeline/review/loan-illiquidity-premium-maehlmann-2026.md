# Leveraged Loan Illiquidity Premium (Illiquid minus Liquid Loans) (`loan-illiquidity-premium-maehlmann-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Leveraged Loan Factors from Public Data (Thomas Maehlmann, 2026). https://doi.org/10.2139/ssrn.7704758
- Found by: ssrn (`doi:10.2139/ssrn.7704758#leveraged-loan-illiquidity-premium`); text used: abstract only (no open full text)
- One of several strategies in this paper: Leveraged loan illiquidity premium: Each month, go long the least liquid leveraged loans and short the most liquid, ranked on a loan-level liquidity measure from the N-PORT price panel, with monthly rebalancing.
- Model: claude-opus-5-5
- Decision: not_replicable. The signal ranks individual leveraged loans by a loan-level illiquidity measure built from SEC Form N-PORT holdings. No free daily price series offers a cross-section of individual loans. Loan ETFs such as BKLN and SRLN give only aggregate exposure, so they cannot form an illiquid-minus-liquid spread.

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
      `python -m pipeline review loan-illiquidity-premium-maehlmann-2026 --match yes` (or `--match no --note "..."`)

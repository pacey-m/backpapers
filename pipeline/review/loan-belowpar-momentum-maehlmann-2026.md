# Leveraged Loan Momentum Among Below-Par Loans (`loan-belowpar-momentum-maehlmann-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Leveraged Loan Factors from Public Data (Thomas Maehlmann, 2026). https://doi.org/10.2139/ssrn.7704758
- Found by: ssrn (`doi:10.2139/ssrn.7704758#leveraged-loan-momentum-among-below-par-loans`); text used: abstract only (no open full text)
- One of several strategies in this paper: Leveraged loan momentum among below-par loans: Each month, buy the leveraged loans with the highest past returns and short those with the lowest, restricted to loans trading below par. Positions are held for about 2-3 months, when the premium peaks; prices come from N-PORT loan holdings.
- Model: claude-opus-5-5
- Decision: not_replicable. The signal ranks individual leveraged loans by past return and price relative to par, which needs loan-level prices from Form N-PORT holdings or dealer quotes. No free daily price series offers this, and loan ETFs such as BKLN or SRLN cannot reproduce a cross-section of single loans.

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
      `python -m pipeline review loan-belowpar-momentum-maehlmann-2026 --match yes` (or `--match no --note "..."`)

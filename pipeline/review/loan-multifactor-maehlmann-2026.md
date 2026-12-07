# Leveraged Loan Multi-Factor Portfolio (Low Idiosyncratic Volatility, Illiquidity, Momentum) (`loan-multifactor-maehlmann-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Leveraged Loan Factors from Public Data (Thomas Maehlmann, 2026). https://doi.org/10.2139/ssrn.7704758
- Found by: ssrn (`doi:10.2139/ssrn.7704758`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategies are cross-sectional factor portfolios of individual leveraged loans, built from loan-level monthly prices taken from SEC Form N-PORT holdings or dealer quotes. Free daily price series cannot supply these: the only loan instruments on Yahoo are a few aggregate loan ETFs (BKLN, SRLN), which allow no cross-section of loans.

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
      `python -m pipeline review loan-multifactor-maehlmann-2026 --match yes` (or `--match no --note "..."`)

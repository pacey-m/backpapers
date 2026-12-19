# Equal-Weight minus Value-Weight S&P 500 Spread (`ew-minus-vw-spread-swade-2023`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Why Do Equally Weighted Portfolios Beat Value-Weighted Ones? (Alexander Swade, Sandra Nolte, Mark Shackleton, Harald Lohre, 2023). https://doi.org/10.3905/jpm.2023.1.482
- Found by: openalex (`doi:10.3905/jpm.2023.1.482`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the equal-weight minus value-weight return spread. It can be tested as a market-neutral long-short, with S&P 500 members at equal weight against a short in SPY (cap-weighted), using daily prices only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights: each member +0.5/N, SPY -0.5. Skip stocks with NaN close on the decision date. Turnover is low because only the equal-weight drift is rebalanced each month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ew-minus-vw-spread-swade-2023 --match yes` (or `--match no --note "..."`)

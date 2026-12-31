# Diverse Minus Homogeneous Hedge Fund Teams (`diverse-teams-hedge-fund-lu-2023`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Diverse Hedge Funds (Yan Lu, Narayan Y. Naik, Melvyn Teo, 2024). https://doi.org/10.1093/rfs/hhad064
- Found by: openalex (`doi:10.1093/rfs/hhad064`); text used: full text (https://lbsresearch.london.edu/id/eprint/3044/1/hhad064.pdf), read in memory, references and proofs removed (16,137 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategy sorts individual hedge funds on how diverse their management teams are. It needs commercial hedge fund databases and biographical data on each manager, none of which can be derived from our daily price data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.054, annual vol: None
- Where: Table 3, Panel A (educational institution diversity), spread of portfolio 1 minus 5: annualised residual return of 5.40% (the seven-factor alpha is 5.16%). These are residuals after fund and team controls, not raw investable returns, for 1994-2016. The main text gives no Sharpe ratio for the spread; Sharpe results are only in the Internet Appendix (Table IA4), which was not available.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review diverse-teams-hedge-fund-lu-2023 --match yes` (or `--match no --note "..."`)

# Abnormal Capital Investment and Stock Returns (`capital-investment-titman-2004`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Capital Investments and Stock Returns (Sheridan D. Titman, K.C. John Wei, Feixue Xie, 2004). https://doi.org/10.1017/s0022109000003173
- Found by: openalex (`doi:10.1017/s0022109000003173`); text used: full text (https://www.nber.org/papers/w9951.pdf), read in memory, references and proofs removed (4,607 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategy ranks stocks on capital expenditure relative to sales over four fiscal years, which needs Compustat accounting data. The engine has only prices, and no price signal can stand in for it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0202, annual vol: None
- Where: Section IV.C and Table 2, all years (July 1973 to June 1996): the CI-spread's benchmark-adjusted mean of 0.168% per month, which the text states as 2.02% per year. It is an excess return over characteristic-matched benchmarks, gross of costs, not the raw spread return. No Sharpe ratio is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review capital-investment-titman-2004 --match yes` (or `--match no --note "..."`)

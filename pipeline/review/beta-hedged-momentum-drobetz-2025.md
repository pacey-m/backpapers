# Beta-Hedged 12-2 Momentum on S&P 500 Stocks (`beta-hedged-momentum-drobetz-2025`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Estimating Stock Market Betas via Machine Learning (Wolfgang Drobetz, Fabian Hollstein, Tizian Otto, Marcel Prokopczuk, 2025). https://doi.org/10.1017/s0022109024000036
- Found by: openalex (`doi:10.1017/s0022109024000036`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/5D19DD38014A2C23E677F85BE5E7148A/S0022109024000036a.pdf/div-class-title-estimating-stock-market-betas-via-machine-learning-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's ML beta models cannot be rebuilt from prices alone, but its market-neutral momentum anomaly hedged with predicted betas can be tested on point-in-time S&P 500 members. We use a shrunk blend of rolling betas, which the paper finds to be the most important predictors.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only members available on the decision date. If a decile has fewer than 5 stocks, hold cash. Returns are simple daily returns. Beta shrinkage mean is across the stocks that pass the observation filter. Targets are held between month-ends.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review beta-hedged-momentum-drobetz-2025 --match yes` (or `--match no --note "..."`)

# Long-Short Mean-Risk Allocation with a Combined VaR and Expected Shortfall Limit (`adj-var-es-alexander-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Beyond regulatory VaR: The impact of internal ES on portfolio selection (Jascha Alexander, Christian Laudagé, Jörn Sass, 2026). https://arxiv.org/abs/2612.30892
- Found by: arxiv (`arxiv:2612.30892`); text used: arXiv HTML (https://arxiv.org/html/2612.30892), references and proofs removed (34,123 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's mean-risk selection, with a combined VaR and ES risk measure across cash, government bonds, equities, real estate and Bitcoin, needs only daily prices, so it can be tested as a rolling long-short allocation with ETF proxies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the candidate grid and the scenario draws once. Build grid values from integers (for example np.arange(-10, 11) / 10) and use a 1e-9 tolerance on the BIL bounds, the gross cap and the 0.10 target. Evaluate candidates in chunks of about 500 (scenario matrix 10000x5 times weights 5xK) and use np.partition for the tail values, to limit memory and run time. Only candidates meeting the return target need their risk computed. Add 1e-12 to the diagonal of S before the Cholesky factorisation. Drop rows with any missing price before taking the last 127. Treat risk values within 1e-12 as ties.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adj-var-es-alexander-2026 --match yes` (or `--match no --note "..."`)

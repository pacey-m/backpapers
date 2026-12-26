# Hedge Fund Cloning with a Dirichlet Particle Filter (`hedge-fund-clone-filter-korsos-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Dirichlet Portfolio Model: Uncovering the Hidden Composition of Hedge Fund Portfolios (Laszlo Frank Korsos, 2026). https://doi.org/10.48550/arxiv.2612.37082
- Found by: openalex (`arxiv:2612.37082#hedge-fund-replication-by-filtered-asset-weights`); text used: arXiv HTML (https://arxiv.org/html/2612.37082), references and proofs removed (11,374 characters), cut to the first 200,000 of 201,027 characters
- One of several strategies in this paper: Hedge fund replication by filtered asset weights: Monthly, estimate long-only weights summing to 1 on SPY, EFA, EEM, MUB, HYG, MBB, GLD, USO and UUP with the paper's Dirichlet particle filter (fixed random seed, concentration 1600, Student-t error), using the QAI hedge fund tracker ETF as a proxy for the unavailable HFRI composite. Hold the one-step-ahead predicted weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's weight filter needs only monthly returns, which daily ETF closes provide, with the QAI hedge fund tracker standing in for the unavailable HFRI composite. It is a return-replication signal on a nine-asset long-only basket, built here as its own entry as requested.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Month-end closes: group the history by calendar month and take the last row of each. Drop rows or months where any of the ten tickers is missing, then keep the last 31 month-end prices (30 returns). With fewer than 25 prices, return zero weights.
- Use np.random.default_rng(12345), created inside the function call so that results do not depend on call order.
- Dirichlet draws: g = rng.standard_gamma(shape_matrix) with shape (10000, 9), then divide each row by its sum. Tiny shape parameters can give zeros, which is fine. Clip the shapes to at least 1e-8 and guard against a zero row sum.
- Compute the likelihoods in logs and subtract the maximum before exponentiating.
- Resampling: np.searchsorted on the cumulative probabilities with rng.random(10000), clipping the index to 9999.
- Return the nine averaged weights, renormalised to sum to exactly 1, and QAI = 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hedge-fund-clone-filter-korsos-2026 --match yes` (or `--match no --note "..."`)

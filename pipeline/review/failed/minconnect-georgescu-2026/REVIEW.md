# Minimum Connectedness Portfolio of Payment Processors and Banks, Market-Hedged (`minconnect-georgescu-2026`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Connectedness Between Digital Payment Processors and Legacy Banks: An R2 Decomposition Approach to Portfolio Construction (Irina Alexandra Georgescu, Jani Kinnunen, 2026). https://doi.org/10.3390/fintech5040103
- Found by: openalex (`doi:10.3390/fintech5040103`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper builds a minimum connectedness portfolio from daily returns of listed payment processors and banks, which can be computed from free daily prices. Only the abstract is available, so the stock list and estimation details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute correlations from the 200 paired observations (demeaned, standardised). Clip tiny negative eigenvalues of Rxx and floor them at 1e-10 before taking the inverse square root. Use np.linalg.solve for P^(-1)1, falling back to the pseudo-inverse if P is singular. P need not be positive definite; if 1'P^(-1)1 is not positive and finite, or no weight is positive after clipping, use equal weights of 1/12. Keep the sum of absolute weights at or below 2 despite floating-point error, for example by multiplying all weights, including SPY, by 0.9999. Yahoo tickers: XYZ is Block (formerly SQ) and FISV is Fiserv (traded as FI from 2023 to 2025). If the data loader has the history only under one symbol, check that it is complete.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review minconnect-georgescu-2026 --match yes` (or `--match no --note "..."`)

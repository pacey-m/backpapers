# Mean-Variance Timing of Commodity and Currency Futures (`mvfutures-biasin-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Macro Asset Allocation with Social Impact Investments (Massimo Biasin, Roy Cerqueti, Emanuela Giacomini, Nicoletta Marinelli, Anna Grazia Quaranta, Luca Riccetti, 2019). https://doi.org/10.3390/su11113140
- Found by: openalex (`doi:10.3390/su11113140#mean-variance-timing-on-commodity-and-currency-futures`); text used: open-access PDF (https://www.mdpi.com/2071-1050/11/11/3140/pdf?version=1559630032), read in memory, references and proofs removed (8,535 characters)
- One of several strategies in this paper: Mean-variance timing on commodity and currency futures: Monthly long-short mean-variance weights from historical mean returns and GARCH volatility forecasts, applied to futures such as CL=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F, 6J=F and 6A=F, with gross exposure capped at 2.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's monthly mean-variance procedure (historical means, GARCH(1,1) volatilities, historical correlations) needs only daily prices, so it can run long-short on commodity and currency futures. Those markets give returns distinct from the main stock and bond allocation.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only data up to the decision date. Forward-fill closes before computing returns, and do not backfill. Treat any return computed from a non-positive price as missing. Demean e_t with the window mean. h_next is the recursion applied once after the last e_t. Break likelihood ties by the first pair in grid order (alpha outer loop, beta inner). Use np.linalg.solve for Sigma^-1 mu. If Sigma is singular or any result is non-finite, return zero weights. The first decision follows the same rule with no special case.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review mvfutures-biasin-2019 --match yes` (or `--match no --note "..."`)

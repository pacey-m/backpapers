# Time-Varying FIGARCH Volatility Timing Across Non-Equity Futures (`fitvgarch-futures-timing-bennasr-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Modelling the volatility of the Dow Jones Islamic Market World Index using a fractionally integrated time-varying GARCH (FITVGARCH) model (Adnen Ben Nasr, Ahdi Noomen Ajmi, Rangan Gupta, 2014). https://doi.org/10.1080/09603107.2014.920476
- Found by: openalex (`doi:10.1080/09603107.2014.920476#fitvgarch-volatility-timing-on-non-equity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: FITVGARCH volatility timing on non-equity futures: Apply the same monthly time-varying FIGARCH variance forecast to size long positions, inversely to variance and with equal risk budgets, in ZN=F, GC=F, CL=F, HG=F, ZC=F and 6E=F futures.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The variance model needs only daily returns, so the volatility-timing idea can be tested on the six listed futures with fully specified assumptions. It trades bonds, metals, energy, grain and currency markets, so it is distinct from the equity-index main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Build one 250-column lag matrix of e² (rows t = 251..N, column k holds e²_{t−k}) and multiply it by the (250 × number of candidates) lambda matrix, then add each candidate's a. This gives all candidate variances at once, so each alternating update is a vectorised argmin.
- Candidate order is d, then phi, then beta, then m, all ascending; on ties take the first (argmin does this).
- Loop over (c, gamma) with c ascending, then gamma ascending. Replace the best solution only if the loss is strictly lower, starting from the constant-parameter solution.
- The lambda matrices and admissibility mask do not depend on the data and can be computed once.
- In the forecast, append each new variance forecast to the e² series before computing the next step. Both parameter sets use the same blended forecast as the future e².
- Prices are back-adjusted, so use only returns. If a price is non-positive or a return is non-finite, drop that return.
- Nothing is stored between months; every decision refits from scratch.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fitvgarch-futures-timing-bennasr-2014 --match yes` (or `--match no --note "..."`)

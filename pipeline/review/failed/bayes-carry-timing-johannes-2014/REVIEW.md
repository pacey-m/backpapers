# Bayesian Carry Timing on Futures with Volatility-Scaled Sizing (`bayes-carry-timing-johannes-2014`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Sequential Learning, Predictability, and Optimal Portfolio Returns (Michael Slater Johannes, Arthur G. Korteweg, Nicholas Polson, 2014). https://doi.org/10.1111/jofi.12121
- Found by: openalex (`doi:10.1111/jofi.12121#bayesian-carry-yield-timing-on-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Bayesian carry-yield timing on futures: Apply the same sequential Bayesian forecast and variance-scaled sizing, long or short, with each market's annualised roll yield as the yield predictor, on ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F. Rebalance monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The sequential Bayesian forecast with volatility-scaled sizing can be applied to futures using only settlement prices and the engine's roll yield. It differs from the main entry in both its predictor (carry) and its markets (bonds, commodities, currencies).

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Roll yield history: if the engine's roll-yield accessor gives values for past dates (up to the decision date), take the value at each past month-end in the window. If it only gives the current value, record (month-end date, roll yield) for each market at every call, in date order, and build the training pairs from these records joined to the price window. Never record the same date twice and never use a record dated after the decision date. In that case early decisions rest mostly on the prior, which is intended.

The roll yield is annualised and assumed to be a fraction (0.05 = 5%); convert it if the engine uses percent. Use the last available close of each calendar month as the month-end. Do not use a partial month as a training return. Drop observations with s(t) = 0 or NaN. The EWMA can be seeded with the first squared return in the window. Solve the 2×2 system with numpy.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bayes-carry-timing-johannes-2014 --match yes` (or `--match no --note "..."`)

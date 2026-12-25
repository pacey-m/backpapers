# Commodity Term Structure Quintile Long-Short (6-Month Average Roll Yield) (`commodity-rollyield-quintile-fuertes-2015`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility (Ana-María Fuertes, Joëlle Miffre, Adrián Fernández-Pérez, 2015). https://doi.org/10.1002/fut.21656
- Found by: openalex (`doi:10.1002/fut.21656#commodity-term-structure-roll-yield`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/6418/1/JFM_SSRN_13Jan2014.pdf), read in memory
- One of several strategies in this paper: Commodity term structure (roll yield): Each month, rank commodities by the log price difference between front and second-nearest futures averaged over the past R months. Buy the highest-roll-yield quintile and short the lowest, and hold for one month. This needs futures curve data.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. A commodity roll-yield long-short quintile strategy can be built from the engine's futures data, which gives each future's annualised roll yield on the decision date. It is a different signal from the main triple-screen entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.3502, annual return: 0.0367, annual vol: 0.1054
- Where: Table 2, Term structure long-short portfolio, average across R = 1, 3, 6, 12 (Sharpe 0.35, mean excess return 3.67%, vol 10.54%). The R = 6 column alone has Sharpe 0.4325, mean 4.47%, vol 10.35%. Sample Feb 1985 to Aug 2011.

## Notes from extraction to coding
If the roll-yield history for the averaging window is not available, fall back to the decision-date value alone. Drop markets with NaN signals before ranking. If the cross-section has fewer than 10 valid markets, use n = 2 per side.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-rollyield-quintile-fuertes-2015 --match yes` (or `--match no --note "..."`)

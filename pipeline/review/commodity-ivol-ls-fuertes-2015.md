# Commodity Futures Idiosyncratic Volatility Long-Short (`commodity-ivol-ls-fuertes-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility (Ana-María Fuertes, Joëlle Miffre, Adrián Fernández-Pérez, 2015). https://doi.org/10.1002/fut.21656
- Found by: openalex (`doi:10.1002/fut.21656#commodity-idiosyncratic-volatility`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/6418/1/JFM_SSRN_13Jan2014.pdf), read in memory
- One of several strategies in this paper: Commodity idiosyncratic volatility: Each month, regress each commodity's daily returns over the past R months on the S&P GSCI and rank by residual standard deviation. Buy the lowest-IVol quintile and short the highest-IVol quintile in equal weights, and hold for one month.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The idiosyncratic-volatility sort needs only daily futures returns, which the engine supplies. The S&P-GSCI factor is replaced by an equal-weighted basket of the traded commodity futures.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.4255, annual return: 0.05, annual vol: 0.1176
- Where: Table 2, Idiosyncratic Volatility, R=12 (S&P-GSCI factor), long-short, Feb 1985-Aug 2011; the mean excess return is 0.0500.

## Notes from extraction to coding
Use simple daily returns from the back-adjusted prices. Drop any future with missing data in the window. The market factor is the cross-sectional mean return per day. If the window has fewer than 10 usable futures, hold no change. Quintile size = max(2, round(N/5)).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-ivol-ls-fuertes-2015 --match yes` (or `--match no --note "..."`)

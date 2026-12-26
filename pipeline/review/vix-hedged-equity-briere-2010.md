# Equities Hedged with a VaR-Calibrated Long VIX Futures Sleeve (`vix-hedged-equity-briere-2010`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility Exposure for Strategic Asset Allocation (Marie Brière, Alexandre Burgues, Ombretta Signori, 2010). https://doi.org/10.3905/jpm.2010.36.3.105
- Found by: openalex (`doi:10.3905/jpm.2010.36.3.105#equity-with-long-volatility-hedge`); text used: open-access PDF (https://dipot.ulb.ac.be/dspace/bitstream/2013/54307/1/RePEc_sol_wpaper_08-034.pdf), read in memory, references and proofs removed (7,077 characters)
- One of several strategies in this paper: Equity with long-volatility hedge: Monthly, hold 63% SPY plus a long VIXY position of 37% times a leverage that makes VIXY's trailing 99% modified monthly VaR equal to SPY's. This is the paper's minimum-VaR mix of equities and long implied volatility.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The equity plus long-volatility mix needs only daily prices of SPY and a VIX short-term futures ETF (VIXY), and the VaR calibration can be computed from trailing prices. It differs from the paper's other mixes because it holds no short-volatility exposure.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.1, annual return: 0.0411, annual vol: 0.0934
- Where: Table 14 (Appendix 4), 'Equity + LV' minimum modified VaR portfolio (63% equity, 37% long volatility), out-of-sample August 1999 to August 2008, in the working-paper version. The in-sample figures for February 1990 to July 1999 (Table 13) are Sharpe 1.15, return 15.88% and volatility 8.64%.

## Notes from extraction to coding
Compute returns with price / price.shift(21) - 1 on the rows where both SPY and VIXY are present, drop NaNs, then take the last 672. The VaR function is applied to each ETF separately, so one may use the historical fallback while the other uses the Cornish-Fisher value. Use np.percentile(r, 1) for the fallback. VIXY has had reverse splits, which adjusted prices already handle.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-hedged-equity-briere-2010 --match yes` (or `--match no --note "..."`)

# Helix Drift: Range-Filtered Mean Reversion in Major Currency Pairs (`helix-drift-nehrebetius-2026-2`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: RiskAnalysisVector: a trade-filtering layer for rule-based crypto and FX strategies — a 12-month own-account study (Dom Inwestycyjny Nehrebetius S.A., 2026). https://doi.org/10.5281/zenodo.24573856
- Found by: openalex (`doi:10.5281/zenodo.24573856`); text used: full text (https://zenodo.org/records/24575385/files/report.pdf), read in memory, references and proofs removed (1,807 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper publishes Helix Drift's entry, filter, stop and time exit on three currency pairs, and currency futures supply the daily high, low and close these need. It is a loose copy because the unpublished ML trade filter and the central-bank meeting blackout cannot be rebuilt.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.669, annual vol: 0.149
- Where: Table 1 (Section 6.1), Helix Drift: own-account results for 2025-12-01 to 2026-11-26, before the profit-share fee, with the ML filter active. Volatility is annualised from monthly returns. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.3, implied range capture); our own choice: CME futures as stand-ins for the spot pairs, and inverting the yen future for USD/JPY
- Rule 2: found in the paper (Section 5.1, Helix Drift); our own choice: Sample standard deviation over 20 closes including today's
- Rule 3: found in the paper (Section 5.1, Helix Drift); our own choice: Wilder smoothing for ADX and ATR
- Rule 4: found in the paper (Section 5.1, Helix Drift); our own choice: Filling at the next session's close
- Rule 5: found in the paper (Section 5.1, Helix Drift); our own choice: 0.25% of NAV risk per trade, one-third cap per pair, size held fixed after entry
- Rule 6: found in the paper (Section 5.1, Helix Drift); our own choice: Stop distance frozen at the signal day and checked on closes only
- Rule 7: found in the paper (Section 5.1, Helix Drift); our own choice: Counting the seven sessions from the entry fill
- Rule 8: found in the paper (Section 5.1, Helix Drift); our own choice: No adding to positions and re-entry allowed from the session after an exit order

## Notes from extraction to coding
Universe is 6E=F, 6B=F, 6J=F on the futures calendar, rebalance D. Futures prices are back-adjusted, so use only scale-free quantities: z, ADX, ATR/close and price ratios.

Inverted yen series: U_close = 1/C, U_high = 1/L, U_low = 1/H. The pair direction d is +1 (long pair) or -1. The instrument weight is d*size for 6E and 6B and -d*size for 6J.

ATR and ADX use standard Wilder definitions. True range = max(H-L, |H-prevC|, |L-prevC|). +DM = up-move if it exceeds the down-move and is positive, else 0; -DM is the mirror case. Smooth TR and DM with alpha = 1/14, seeded with the first 14-value average. DX = 100*|+DI - -DI|/(+DI + -DI), taken as 0 if the denominator is 0. ADX is the Wilder average of DX. Use all history available up to the decision date. Skip bars with missing high or low. If the standard deviation or ATR is zero or NaN, open no trade.

Stop: the signal day is the session before the position's entry date, so recompute a = ATR14/close there (on the inverted series for yen). Let P be the pair price (inverted for yen) and P_entry the fill price in the same orientation (1/entry price for 6J). Exit when d*(P_t/P_entry - 1) <= -2a.

Time exit: count the sessions after the entry fill date up to and including the decision date. When the count is 6 or more, set the weight to 0.

Return 'no change' on days with no entry or exit. When one pair changes, keep the other open pairs at their existing size (the size computed from their own signal day), not a freshly computed one. All pairs start flat at the first decision. The inequalities for ADX < 20 and |z| > 2 are strict.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review helix-drift-nehrebetius-2026-2 --match yes` (or `--match no --note "..."`)

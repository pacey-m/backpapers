# Trend-Following Risk-Parity ETF Portfolio (Pre-Registered Bet A) (`trend-risk-parity-etf-helm-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Three Pre-Registered Bets: A One-Shot Out-of-Sample Test of Retail Strategy Candidates (Christopher Helm, 2026). https://doi.org/10.6084/m9.figshare.34781529
- Found by: openalex (`doi:10.6084/m9.figshare.34781529`); text used: full text (https://figshare.com/articles/preprint/Three_Pre-Registered_Bets_A_One-Shot_Out-of-Sample_Test_of_Retail_Strategy_Candidates/34781529/1/files/70636365.pdf), read in memory, references and proofs removed (2,893 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's core bet (A) is a monthly trend-filtered, inverse-volatility portfolio of eight liquid US ETFs with a volatility cap and a no-trade band, all computable from daily closes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.64, annual return: None, annual vol: None
- Where: Table 2, row A, validation period January 2016 to February 2026: euro-based, net of the paper's costs, excess over euro cash. This period was used for selection. Table 3 gives 0.08 for the 165-day out-of-sample window (March to October 2026).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix E, Data catalogue (prices); Appendix D, Grid); our own choice: The eight-ticker list is inferred from the data catalogue; use of US-dollar closes
- Rule 2: found in the paper (Table 1, bet A); our own choice: 63-session volatility window
- Rule 3: found in the paper (Table 1, bet A; Section 6); our own choice: Including the decision day in the average
- Rule 4: found in the paper (Appendix A, bet A)
- Rule 5: found in the paper (Appendix B, Execution)
- Rule 6: found in the paper (Section 5, Simulator semantics; Appendix B)
- Rule 7: found in the paper (Section 5, Simulator semantics); our own choice: Rebuilding current weights with a 12-month replay

## Notes from extraction to coding
Month-end decisions only. An ETF has data if it has at least 200 closes (all eight do for the whole backtest). Use ddof=1 for all standard deviations and annualise with sqrt(252); the annualisation cancels in the base weights. Compute targets (rules 2-4) at each of the 12 previous month-ends plus the current one, using only data up to that month-end (this needs about 460 sessions of history). The first replayed month starts from zero holdings, so its targets are all entries. A zero test on weights can use abs(w) < 1e-9; also skip any change smaller than 1e-9. In the replay, a weight kept by the band stays at its drifted value. Return the resulting full weight vector for all eight tickers; do not apply the band a second time.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trend-risk-parity-etf-helm-2026 --match yes` (or `--match no --note "..."`)

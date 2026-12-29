# Structural-Break-Reset 20/50 EMA Crossover on the NIFTY 50 (`sb-ema-nifty-shah-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Structural Break-Adjusted Moving Averages: Evaluating Exponential Trend-Following Rules Across Pre- and Post-Pandemic NIFTY 50 Regimes (Nirav Shah, 2026). https://doi.org/10.55041/ijcope.v2i12.073
- Found by: openalex (`doi:10.55041/ijcope.v2i12.073`); text used: full text (https://ijcope.org/wp-content/uploads/2026/12/tructural-Break-Adjusted-Moving-Averages-Evaluating-Exponential-Trend-Following-Rules-Across-Pre-and-Post-Pandemic-NIFTY-50-Regimes.pdf), read in memory, references and proofs removed (1,106 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule (BIC-selected trend breaks, then a 20/50 EMA crossover restarted at each break) needs only daily NIFTY 50 closes, and it can be traded through an India ETF. The paper dates its breaks using the full sample, so we must re-estimate them on past data only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.991, annual return: 0.1245, annual vol: 0.1184
- Where: Table 3, p. 4, row SB-Adjusted EMA (20/50): NIFTY 50, January 2020 to November 2026, net of 10 bps one-way costs. Break dates were chosen using the full sample.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: the rolling 700-session window and re-estimation on past data only
- Rule 2: found in the paper (Section 3.2); our own choice: minimum segment length of 63 sessions
- Rule 3: found in the paper (Section 3.2)
- Rule 4: found in the paper (Section 3.2); our own choice: the 0.05 level, truncation at the decision date and ignoring breaks that fail
- Rule 5: found in the paper (Section 3.3); our own choice: seeding with the break-date close and the fallback when no break passes
- Rule 6: found in the paper (Section 3.3); our own choice: applying the stated long-or-cash form to the 20/50 pair; trading INDY
- Rule 7: found in the paper (Section 3.3)

## Notes from extraction to coding
Drop NaNs from ^NSEI before computing (NSE and NYSE holidays differ); if ^NSEI is forward-filled on NSE holidays, that is acceptable. Require at least 315 observations (5 segments of 63) before trading; otherwise weight 0. Compute segment SSRs for all (start, end) pairs with numpy prefix sums (vectorised) and then run the DP, so that the daily call is fast. Use the local index 0..n-1 as the time regressor. Chow test with 2 parameters: F = ((SSR_pooled - SSR1 - SSR2)/2) / ((SSR1 + SSR2)/(n_w - 4)). The p-value has the closed form p = (1 + 2F/(n_w - 4)) ** (-(n_w - 4)/2). Use pandas ewm(span=N, adjust=False) on the slice starting at the break date. Equality of the two EMAs (as on the first day of a restart) means cash. The result is recomputed from scratch each call, with no stored state.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sb-ema-nifty-shah-2026 --match yes` (or `--match no --note "..."`)

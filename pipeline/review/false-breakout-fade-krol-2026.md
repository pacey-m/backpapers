# False-Breakout Fade of Dormant 20-Day Extremes (S&P 500, Gold, Oil) (`false-breakout-fade-krol-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Steretic Logic as a Risk Filter for Trend-Following Trading Systems: Gains over Classical Rules and Limits of the Theory (Oleksandr Krol, 2026). https://doi.org/10.5281/zenodo.24969583
- Found by: openalex (`doi:10.5281/zenodo.24969583#false-breakout-fading-with-a-dormant-level-filter`); text used: full text (https://zenodo.org/records/24969584/files/sl_markets.pdf), read in memory, references and proofs removed (1,648 characters)
- One of several strategies in this paper: False-breakout fading with a dormant-level filter: When a new 20-day high closes back below the prior high (or the reverse for lows), go short (or long), but only if the broken extreme is at least 10 days old. The stop sits beyond the extreme, with a 2R target, decided daily on SPY, GLD and USO. This is a reversal signal; it lost money in the paper even with the filter.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests false-breakout fading with a dormant-level filter (rule FC), and it can be computed from daily highs, lows and closes. It is a loose copy: only three of the five markets are traded, stops and targets cannot fill at their levels, and several trade details are not stated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.63, annual return: -0.028, annual vol: None
- Where: Table 3, row FC (false breakout with dormant level), 2018–2026 columns: Sharpe -0.63, CAGR -2.8%, after costs, 1% risk per trade, five instruments including Bitcoin and Ether. For 2000–2017 the same row shows Sharpe -0.30 and CAGR -0.9%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Data and methods, 'Data'); our own choice: ES=F stands in for the index; Bitcoin and Ether left out; one trade per market
- Rule 2: found in the paper (Section 4, 'Strategies'); our own choice: Exact failure condition (close at or inside the prior extreme); skipping days with both setups
- Rule 3: found in the paper (Table 2, row 'Dormant level'); our own choice: Age counted in sessions from the most recent bar that set the extreme
- Rule 4: found in the paper (Section 4, 'Strategies'); our own choice: No buffer beyond the extreme; signal-day close as the reference price for R and the target
- Rule 5: found in the paper (Section 4, 'Costs and accounting'); our own choice: Cap of 2/3 of NAV per market; fill at the next close; fixed weight while open
- Rule 6: found in the paper (Section 4, 'Strategies'); our own choice: Touch detected on daily high or low, exit at the next close, no time limit
- Rule 7: found in the paper (Section 4, 'Costs and accounting'); our own choice: Ignoring new setups while open, no same-day re-entry and idle capital in cash are not stated in the paper

## Notes from extraction to coding
Treat each market separately and count its sessions on its own non-missing high, low and close rows.

The strategy can be stateless. For an open position, the signal day t is the session immediately before the entry (fill) date. Recompute from day t: the stop as a ratio to close_t, the target ratio (2R the other way) and the weight min(0.01 / d, 2/3), where d = |stop - close_t| / close_t. Apply the ratios to close_t as it appears in the current history, so that back-adjustment rescaling does not move the levels.

Check stop and target on every session from t+1 (the fill day included) through today. If any of them touched a level, target weight 0. This also covers a touch on the fill day itself.

A touch means high >= stop or low <= target for a short, and low <= stop or high >= target for a long.

Return 'no change' when no market opens or closes. When one market changes, give the other open markets their original entry weight (recomputed as above). The setup needs 20 prior sessions. d is strictly positive by construction, but guard against zero or missing values.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review false-breakout-fade-krol-2026 --match yes` (or `--match no --note "..."`)

# Helios Grid: Range Grid Trading in EUR/GBP and AUD/USD (`fx-range-grid-nehrebetius-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: RiskAnalysisVector: a trade-filtering layer for rule-based crypto and FX strategies — a 12-month own-account study (Dom Inwestycyjny Nehrebetius S.A., 2026). https://doi.org/10.5281/zenodo.24573856
- Found by: openalex (`doi:10.5281/zenodo.24573856#helios-grid-fx-range-grid`); text used: full text (https://zenodo.org/records/24575385/files/report.pdf), read in memory, references and proofs removed (1,807 characters)
- One of several strategies in this paper: Helios Grid FX range grid: Daily grid trading on EUR_GBP and AUD_USD inside the 20-day high/low range, with eight equally spaced and equally sized levels, stopped when a daily close breaks out of the range.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Helios Grid is a stated FX strategy with reported own-account results, and its core can be tested on daily rates for both of its pairs. It differs from the Helix Drift entry in its pairs and signal (a position built level by level inside a price range), but it is only a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.355, annual vol: 0.092
- Where: Table 1, Helios Grid: firm's own accounts, 2025-12-01 to 2026-11-26, gross of the profit-share fee, with the unpublished ML filter active; volatility from monthly returns. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, Helios Grid); our own choice: Daily decision on closing rates and replaying the state over all history
- Rule 2: found in the paper (Section 5.1, Helios Grid); our own choice: High and low taken from daily closes, including today's
- Rule 3: found in the paper (Section 5.1, Helios Grid); our own choice: Levels placed strictly inside the range at ninths
- Rule 4: found in the paper (Appendix A, Table A.1); our own choice: Definition of a bounce and of the zone near each edge
- Rule 5: found in the paper (Section 5.1, Helios Grid); our own choice: Cost per trade of 2 basis points and a range fixed while the grid is active
- Rule 6: found in the paper (Section 5.1, Helios Grid); our own choice: Long lots in the lower half, short lots in the upper half, exit one level away, initial lots at opening
- Rule 7: found in the paper (Section 5.1, Helios Grid); our own choice: Lot size of 12.5% of NAV and the cap of 50% per pair
- Rule 8: found in the paper (Section 5.1, Helios Grid); our own choice: A new grid may be set up from the next session
- Rule 9: found in the paper (Section 5.1, Helios Grid); our own choice: Trading only on days when lots change

## Notes from extraction to coding
Use the full history on each call (expanding window) and replay both grids from the first date with at least 20 closes; no lookahead, since each day uses only closes up to that day.

Order of operations per pair per day:
- If a grid is active: first test for a break (close > H or close < L, strictly). If broken, clear all lots and deactivate, and do not open a new grid that same day.
- If still active: for each lot, if open, test its exit; if flat, test its entry. A lot cannot both open and close on the same day.
- If no grid is active (and none was stopped today): compute H and L from the last 20 closes including today, check the bounce and spacing conditions, and if they pass, activate and open the lots whose entry conditions today's close meets.

A run is a maximal block of consecutive closes inside the zone within the 20-close window; a run cut off by the window start counts as one. Skip the setup if H == L.

Level comparisons are inclusive (<= for buys, >= for sells).

Return 'no change' when today's lot vector for both pairs equals yesterday's replayed one. On the first decision of the backtest, or whenever current holdings do not match the replayed state in sign or zero versus non-zero, send the targets. Lot counts can net to the same weight while the lots differ; sending the same weight again is harmless.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-range-grid-nehrebetius-2026 --match yes` (or `--match no --note "..."`)

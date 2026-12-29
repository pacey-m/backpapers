# Central-Tendency Pairs Trading with a Moving Mean-Reversion Level (`robust-pairs-binkert-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity (Balint Binkert, David Itkin, Paul Mangers Bastian, Josef Teichmann, 2026). https://doi.org/10.1111/mafi.70072
- Found by: openalex (`doi:10.1111/mafi.70072`); text used: full text (https://arxiv.org/html/2512.24906), read in memory, references and proofs removed (38,514 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's pairs-trading strategy (position proportional to the gap between a spread and its moving central level) needs only prices. The paper tests it on simulations only, so the pairs, the construction of the central level and the estimation windows are our choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.3.1); our own choice: The four ETF pairs and equal capital per pair.
- Rule 2: found in the paper (Section 7.3.1, eq. (102)); our own choice: Regression with intercept, 252-session window, monthly update, flat when the hedge ratio is not positive.
- Rule 3: found in the paper (Section 7.3.2, with eq. (104) and (110)); our own choice: Reading the decay rate as the factor speed of 0.5 per year, applying the average to the spread itself, the zero starting value and the 700-session warm-up.
- Rule 4: found in the paper (Section 1, Introduction); our own choice: The estimator and its 252-session window.
- Rule 5: found in the paper (Section 7.3.2, eq. (106) and (110)); our own choice: Using the simulation value kappa = 1 for real pairs.
- Rule 6: found in the paper (Section 7.3.1, eq. (103)); our own choice: The quarter-of-NAV capital per pair.
- Rule 7: our own choice: Daily trading and the gross exposure cap of 2.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Y uses an invented 60-session half-life (about 2.9 per year), faster than the spread's own reversion. The paper ties exponentially weighted updates to Y's assumed drift, with κ_Y = 1/2 per year against κ_X = 1. Use decay 0.5/252 per session (half-life about 350 sessions), with a correspondingly longer warm-up, up to 700 sessions. (the paper: "if the investor uses exponentially weighted updates to their forecast")

## Notes from extraction to coding
Use daily rebalancing and recompute everything from the price history on each call (no state needed). The 'previous calendar month end' is the last session in the history whose month differs from the decision date's month, also when the decision date is itself a month-end. The estimation window is the 252 sessions ending on that session. If a pair lacks 252 valid sessions there, or c is zero or not finite, set that pair's weights to 0. For Y, take the last min(700, available) sessions in which both legs have prices, ending on the decision date, start at 0 and apply the plain recursion (no weight normalisation, i.e. not pandas adjust=True). Do not delay trading if fewer than 700 sessions are available. Apply the gross cap after combining all four pairs. The weights do not depend on how the adjusted price series are scaled.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review robust-pairs-binkert-2026 --match yes` (or `--match no --note "..."`)

# Netted Carry and Momentum Across Futures Markets (`netted-carry-momentum-futures-dong-2026`)

- Outcome: **failed** on 2026-12-29 (AI-generated, unverified)
- Paper: Carry and Momentum in Cryptocurrency Perpetual Futures: Funding Crowding, Structural Regimes, and Multi-Factor Portfolio Construction (2020–2026) (Xia Dong, 2026). https://doi.org/10.5281/zenodo.25529039
- Found by: openalex (`doi:10.5281/zenodo.25529039#netted-carry-and-momentum-on-futures`); text used: full text (https://zenodo.org/records/25529040/files/Dong_2026_Carry_and_Momentum_Crypto_Perpetuals.pdf), read in memory, references and proofs removed (1,861 characters)
- One of several strategies in this paper: Netted carry and momentum on futures: The paper's 50/50 netted construction applied to a different asset class: rank commodity, Treasury, equity-index and currency futures by momentum (average of 7-, 14- and 28-day return ranks) and by carry (annualised roll yield, replacing funding rates). Go long the top quarter and short the bottom quarter on each, net the two, and hold seven overlapping daily tranches.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's netted 50/50 momentum and carry construction, built for crypto perpetuals, can be applied to futures with daily settlement prices, using roll yield in place of the funding rate. The paper itself does not test futures, so this is the authors' rule applied to another market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.57, annual return: 0.4052, annual vol: 0.235
- Where: Table 2, Panel B, p. 7: Top-30 Netted 50/50 Mix, Feb 2020 to Nov 2026, net of 5 bps one-way costs. This is on crypto perpetual futures, not the traditional futures traded here; the paper reports no figure for those.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Algorithm 1, step 2, p. 6); our own choice: Using all 36 futures with no volume screen, and the history requirement in sessions.
- Rule 2: found in the paper (Section 3, Algorithm 1, step 3, p. 6); our own choice: Conversion of 7/14/28 calendar days to 5/10/20 sessions.
- Rule 3: found in the paper (Section 3, Algorithm 1, step 3, p. 6); our own choice: Roll yield in place of negated funding, and windows of 2/5/10 sessions.
- Rule 4: found in the paper (Section 3, p. 5); our own choice: Quartiles are taken over all eligible futures, not a volume-ranked Top-30.
- Rule 5: found in the paper (Section 3, p. 6)
- Rule 6: found in the paper (Section 3, p. 5); our own choice: 5 session tranches in place of 7 calendar-day tranches.
- Rule 7: found in the paper (Section 3, Algorithm 1, step 4, p. 6)

## Notes from extraction to coding
Mid-rank mapping (our choice): with N ranked markets and tie-averaged rank r from 1 to N, score = 2*(r-1)/(N-1) - 1. Round inputs to 12 decimals before ranking. A k-session return is P[d]/P[d-k] - 1 on the back-adjusted series.

Quartile cutoff: each leg has 0.25*N slots, which may be fractional. Fill from the best (or worst) score downwards. A tied group that crosses the boundary splits the remaining slots equally. Then normalise each leg to 0.5.

Roll-yield history: if the engine only exposes the roll yield on the decision date, store it per date in the strategy object on each daily call, including warm-up calls if there are any. The carry windows need up to 10 sessions, and the 5 tranches need carry scores for d-4..d, so about 14 sessions of stored values are needed. Start as soon as that history exists. A missing roll yield on a day is skipped in the mean; a market with no value in a window is left out of the carry ranking.

Tranches: recompute or cache the combined vector for each of d-4..d using only data up to that date, giving zero weight to markets not eligible then. Set the weight to 0 for any market with no price on d, then rescale so that longs and shorts are each 0.5 (scale each side separately if this removal unbalances them).

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review netted-carry-momentum-futures-dong-2026 --match yes` (or `--match no --note "..."`)

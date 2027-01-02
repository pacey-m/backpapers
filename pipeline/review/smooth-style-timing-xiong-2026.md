# Smooth Macro Score Timing of Growth/Tech vs Defensive Income ETFs (`smooth-style-timing-xiong-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Continuous Timing Signals for Growth-Defensive Style Allocation: Factor Attribution, Risk Matching, and Out-of-Sample Evidence (Zheli Xiong, 2026). https://arxiv.org/abs/2605.20636
- Found by: arxiv (`arxiv:2605.20636`); text used: full text (https://arxiv.org/html/2605.20636), read in memory, references and proofs removed (1,945 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a complete daily allocation rule between two ETF baskets, and all its inputs (the ETFs, SPY, ^VIX, ^TNX) are available. The main selected smooth-score policy is built; the bond/credit overlay needs a FRED spread series we do not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.01, annual return: 0.1924, annual vol: 0.1929
- Where: Table 7, row 'Selected Smooth Score', 2017-06-28 to 2026-05-15, 10bp cost (alpha 0.50, lambda_s 0.50, lambda_c 0.05, MaxTilt 50%, tau_w 0.75, eta 0.05). This configuration was selected in sample from a local grid; annual return is the CAGR.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction)
- Rule 2: found in the paper (Section 3, Data and Portfolio Construction); our own choice: Averaging the other members if one lacks a return after the common start
- Rule 3: found in the paper (Section 5, Smooth Continuous Score Policy); our own choice: Expanding window for the input z-scores, history starting in 2015 for market inputs, 20-observation minimum
- Rule 4: found in the paper (Section 5, equations 3-7); our own choice: Drawdown measured from the running peak; compounding of the 126-day G-D return
- Rule 5: found in the paper (Section 5, equations 8-17)
- Rule 6: found in the paper (Section 5, equations 18-21; Section 6.2, equation 31)
- Rule 7: found in the paper (Abstract; Section 5, equations 22-23; Section 6.2); our own choice: Starting weight of 0.5
- Rule 8: found in the paper (Section 5, after equation 23); our own choice: Cash before the first defined score

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules build basket returns from 2015, leaving out members not yet listed (called our choice). The paper uses a common G/D sample from 2016-12-21. Start R_G - R_D only once all ten ETFs have returns, so g and its expanding z-score exclude the partial-basket history of 2015-2016. (the paper: "source return sample begins on December 21, 2016")

## Notes from extraction to coding
Request all history (expanding). Recompute every series from the start of the data on each call, so that the EWMA weight is deterministic and needs no stored state. Forward-fill ^TNX and ^VIX onto the NYSE sessions. The 21-session changes are level differences, and the units of ^TNX do not matter after z-scoring. P = share of the last 756 non-missing VIX closes (including today) that are <= today's close; it requires the full 756 observations.

Baskets: forward-fill ETF prices with a limit of 3 sessions, then compute returns without any further filling. Find the first date >= 2016-12-21 on which all ten ETFs have a non-missing return, and set R_G - R_D to NaN (drop it) before that date. The 126-session compounded return needs 126 non-missing daily values, so g and its expanding z-score contain no data from 2015-2016 partial baskets.

Each expanding z-score uses only non-missing values up to t, ddof=1, minimum 20 observations, and is NaN if the standard deviation is 0. The warm-ups stack (vh, then z(i1..i4), then z(Raw)), so the first defined score should fall around spring 2018.

vh, r and g inside the softplus and interaction formulas are the z-scored values defined in rule 4, with signs as given. RateQuiet uses the z-scored r.

The EWMA starts at 0.5 and updates only on dates where S is defined. If S is missing on a later date, carry w forward.

Trade only ETFs that have a price on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review smooth-style-timing-xiong-2026 --match yes` (or `--match no --note "..."`)

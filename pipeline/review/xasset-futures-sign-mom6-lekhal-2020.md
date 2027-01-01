# Six-Month Winner-Minus-Loser Momentum Across Futures Markets (`xasset-futures-sign-mom6-lekhal-2020`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Does the Adaptive Market Hypothesis explain the evolution of emerging markets efficiency? Evidence from the Moroccan financial market (Mostafa Lekhal, Ahmed El Oubani, 2020). https://doi.org/10.1016/j.heliyon.2020.e04429
- Found by: openalex (`doi:10.1016/j.heliyon.2020.e04429#cross-asset-futures-time-series-momentum`); text used: full text (https://pmc.ncbi.nlm.nih.gov/articles/PMC7371764/), read in memory, references and proofs removed (13,977 characters)
- One of several strategies in this paper: Cross-asset futures time-series momentum: Apply the same 6-month sign momentum rule monthly to equity index, Treasury, energy, metals and currency futures (ES, NQ, ZN, CL, GC, 6E, 6J), long or short with equal risk slices.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no time-series sign rule: its only momentum strategy is a cross-sectional six-month winner-minus-loser quintile rule on Moroccan stocks. That rule can be applied unchanged to a cross-asset futures universe, so this entry uses the authors' ranking, skipped month and six-month overlapping holding instead of the sign rule in the earlier one-line description.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1.3, Momentum profits test); our own choice: The 35-market futures universe and the use of back-adjusted price ratios.
- Rule 2: found in the paper (Section 3.1.3, Momentum profits test)
- Rule 3: found in the paper (Section 3.1.3, Momentum profits test); our own choice: Rounding of the number of markets per quintile.
- Rule 4: found in the paper (Figure 7 notes, Section 4.3); our own choice: The 100% long and 100% short scale.
- Rule 5: found in the paper (Section 3.1.3, Momentum profits test)

## Notes from extraction to coding
Take the last available close of each calendar month, including the current month at the decision date. With month-end closes indexed so that m[0] is the current month t, the selection formed k months ago (k = 0..5) uses m[k+1] / m[k+7] - 1. This needs 13 month-ends (m[0]..m[12]).

For each selection, include only markets with both closes present and positive, set n = int(round(N/5)), and skip the selection if N < 5. Break ties deterministically by the order of the instruments list. Weights are +1/n for winners and -1/n for losers. Average over the six selections, dividing by 6. If fewer than six selections can be formed at the start, return no positions until all six can. Gross exposure is at most 2.

A market with no price at the current decision date gets weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review xasset-futures-sign-mom6-lekhal-2020 --match yes` (or `--match no --note "..."`)

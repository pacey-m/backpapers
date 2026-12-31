# Month-End Rebalancing Flow Front-Running with Reversal (SPY vs TLT) (`monthend-flows-mthembu-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Six Remixed Anomalies, One Frozen Test: Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the Month Does Not (Sihlangu Mthembu, 2026). https://doi.org/10.5281/zenodo.24629009
- Found by: openalex (`doi:10.5281/zenodo.24629009#month-end-rebalancing-flow-front-running-spy-vs-tlt`); text used: full text (https://zenodo.org/records/24629010/files/Mthembu-2026-Six-Remixed-Anomalies.pdf), read in memory, references and proofs removed (2,882 characters)
- One of several strategies in this paper: Month-End Rebalancing Flow Front-Running (SPY vs TLT): When the month-to-date return gap between SPY and TLT exceeds 2%, short the winner and buy the loser from 1 session before month-end to the last close, then hold the opposite position for the first 2 sessions of the new month. Daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the month-end flow front-running rule on SPY and TLT and reports its chosen variant (k=1, reversal=2, threshold=0.02). It needs only daily closes of two long-lived ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.63, annual return: None, annual vol: None
- Where: Table 2 (p. 4) and Section 3.4: holdout 2014-2026 Sharpe ratio of the chosen variant (k=1, reversal=2, threshold=0.02), net of 0.03% one-way costs and in excess of cash.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, Month-end flows)
- Rule 2: found in the paper (Section 2.2, Month-end flows; threshold value in Table 5); our own choice: Measuring the month-to-date gap at the close of L-2, our reading of the one-day data lag in Section 2.1
- Rule 3: found in the paper (Section 2.2, Month-end flows; Table 5); our own choice: Leg size of 100% of NAV each
- Rule 4: found in the paper (Section 2.2, Month-end flows); our own choice: Reversal only after a triggered month-end
- Rule 5: found in the paper (Section 2.2, Month-end flows); our own choice: Staying flat outside the two legs

## Notes from extraction to coding
The strategy must know how many NYSE sessions remain in the month without looking ahead. Build the holiday calendar deterministically with pandas and math: New Year's Day, MLK Day, Presidents' Day, Good Friday (Easter algorithm), Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with weekend observance rules (a Saturday New Year's Day is not observed on the preceding Friday). A date is L-2 when exactly two sessions remain after it in its month, L-1 when one remains, and L when none remain.

The signal base is the last close dated in the previous calendar month. At the L-1 decision, recompute the gap from closes up to L-2 (the second-to-last row of the history), not including the L-1 close.

On L-2 return explicit zeros if the month does not trigger. On L-1 of a non-triggered month, keep zero. On L return no change. On the first session of a month return zeros. On all other days return no change, or zeros if flat. The comparison is strict: |gap| > 0.02.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monthend-flows-mthembu-2026 --match yes` (or `--match no --note "..."`)

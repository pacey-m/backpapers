# Trended G10 Currency Momentum (High Trend-Clarity Winners minus Losers) (`trended-fx-momentum-cai-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Trended Momentum (Charlie Xiaowu Cai, Lin Peng, Kevin Keasey, 2026). https://doi.org/10.1017/s0022109026103275
- Found by: openalex (`doi:10.1017/s0022109026103275#trended-currency-momentum-g10`); text used: open-access PDF (https://eprints.whiterose.ac.uk/id/eprint/246924/1/26353_Trended_Momentum.pdf), read in memory
- One of several strategies in this paper: Trended currency momentum (G10): Each month, compute each G10 currency's 11-month spot return against USD (skipping the latest month) and the R² of its daily spot rate on time over that window. Within the high-R² tercile, go long the winner and short the loser currencies (via USD pairs), holding for six months with monthly overlapping cohorts.
- Model: claude-opus-5-5
- Decision: replicate. The currency leg of the paper needs only daily spot exchange rates: an 11-month formation return and the R² of a time-trend fit, both computable from G10 currency pairs. It trades currencies on a monthly schedule with overlapping six-month cohorts, so it is clearly distinct from the main S&P 500 stock entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Derive month-ends from the history index: group by (year, month) and take the last date. Month-end t is the decision date only if it is the last session of its month; the engine calls on month-end with rebalance M, so the last row is month-end t. A cohort formed at month-end t-k needs 13 month-ends ending at t-k (t-k-12 through t-k-1, plus t-k itself as the formation date). Skip a cohort if there is not enough history. When computing a cohort for t-k, use only data up to month-end t-k-1 for the signals; month-end t-k is just the formation date. For R², use numpy: x = arange(n), y = values; R² = corr(x, y)**2, with NaNs dropped first. If y is constant, set R² = 0. Break PRET ties by pair order in the instrument list. With all 9 currencies valid, the high-TC group has 3. If fewer than 2 currencies are valid, the cohort is empty (all zero). Return all 9 pairs with weights, including zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trended-fx-momentum-cai-2026 --match yes` (or `--match no --note "..."`)

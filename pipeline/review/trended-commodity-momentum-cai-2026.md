# Trended Commodity Momentum with Commodity ETFs (`trended-commodity-momentum-cai-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Trended Momentum (Charlie Xiaowu Cai, Lin Peng, Kevin Keasey, 2026). https://doi.org/10.1017/s0022109026103275
- Found by: openalex (`doi:10.1017/s0022109026103275#trended-commodity-momentum-commodity-etfs`); text used: open-access PDF (https://eprints.whiterose.ac.uk/id/eprint/246924/1/26353_Trended_Momentum.pdf), read in memory
- One of several strategies in this paper: Trended commodity momentum (commodity ETFs): Within a universe of commodity ETFs (for example GLD, SLV, USO, UNG, DBA, DBB, CPER, CORN, WEAT), split assets into trend-clarity groups by the R² of price on time over the 11-month window that skips the latest month. Within the high-clarity group, go long past winners and short past losers, rebalancing monthly with a six-month holding period.
- Model: claude-opus-5-5
- Decision: replicate. The paper's commodity test conditions winner-minus-loser momentum on trend clarity, the R² of price on time over the formation window. Both the signal and the past return can be computed from daily closes of commodity ETFs. Its instruments (commodity ETFs), asset class and long-short construction make it distinct from the library's stock and FX entries for the same paper.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify month-ends as the last available session of each calendar month in the price index. To rebuild the five past cohorts, recompute the signal at each of the previous five month-ends using only data up to that date: truncate the history, then apply the same function. If a past cohort cannot be computed because history is insufficient (early in the sample), treat it as an empty cohort (zero weights) but still multiply cohorts by 1/6, so exposure builds up gradually. Compute R² with numpy on the raw price level, not log price, after dropping NaNs within the window. If the variance of price is zero, set TC to 0. Formation needs about 18 months of history for the oldest cohort (about 380 sessions), which fits the roughly 700-session window. For ceil(N/3) and k, use integer math; with N = 15 the high group has 5 ETFs and k = 2. Break ties by ticker order to stay deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trended-commodity-momentum-cai-2026 --match yes` (or `--match no --note "..."`)

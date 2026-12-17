# Seykota Exponential Average Crossover on a Futures Basket (`seykota-ema-futures-basket-rane-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Legends Versus the Index: A Preregistered Backtest of Famous Traders' Published Rules (Sharven Rane, 2026). https://doi.org/10.5281/zenodo.24966072
- Found by: openalex (`doi:10.5281/zenodo.24966072#seykota-ema-crossover-on-futures`); text used: open-access PDF (https://zenodo.org/records/24966073/files/legends-vs-index.pdf), read in memory
- One of several strategies in this paper: Seykota EMA crossover on futures: Go long a futures contract when its fast exponential average (150-day) crosses above the slow one (15-day), and exit on the cross below. Applied to equity-index, Treasury, energy, metals and grain futures with roughly equal risk sizing, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Seykota's exponential-average crossover is fully mechanical and can be run on CME futures from daily prices. This version trades a diversified futures basket (equity indices, Treasuries, energy, metals, grains) long-only, so it is not a copy of the main ETF-basket entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Long-only. The signal is the state fast EMA(15) > slow EMA(150), computed on the back-adjusted futures close. Compute EMAs recursively over the available window, seeded with the first close. Skip markets with NaN or short history (<160 observations). Vol is the 60-day std of daily simple returns times sqrt(252). Weight is min(0.5, 0.15/vol/12). If gross exceeds 2, scale down. Return all 12 tickers with weight 0 where flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review seykota-ema-futures-basket-rane-2026 --match yes` (or `--match no --note "..."`)

# Currency Prospect-Theory Value Long-Short (G10) (`fx-prospect-theory-xu-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Prospect Theory and Currency Returns: Empirical Evidence (Qi Lei Xu, Roman Kozhan, Mark Taylor, 2026). https://doi.org/10.1017/s0022109026103469
- Found by: openalex (`doi:10.1017/s0022109026103469`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0325C341CB05C04D9AC46DB5E8F22156/S0022109026103469a.pdf/div-class-title-prospect-theory-and-currency-returns-empirical-evidence-div.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The signal is a prospect-theory value computed only from each currency's past monthly spot returns against the USD, and the strategy is a monthly cross-sectional long-short sort of G10 currencies. The engine's G10 currency pairs with rollover cover it directly. The main compromise is a shorter 30-month window, because the engine provides only about 700 sessions of history.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.59, annual return: 0.0504, annual vol: None
- Where: Table 3, Panel A, PTP column (P1 minus P5, quintile sort, 15 developed currencies, Jan 1990 to Feb 2018, excess returns before transaction costs): mean 0.42% per month (5.04% per annum) and Sharpe ratio 0.59 per annum, as stated in Section IV.A.

## Notes from extraction to coding
Month-ends: group the forex price index by (year, month) and take the last available row in each group; the current decision date is treated as the latest month-end. Convert USD_X pairs to the dollar value of the foreign currency (1/price) before computing returns. If a currency has fewer than 31 month-end prices, skip that rebalance and return no positions; the backtest starts once all nine currencies have 30 returns. Ties in TK: break them by currency order in the universe list. Use the TK parameters exactly: alpha 0.88, lambda 2.25, gamma 0.61 (gains), delta 0.69 (losses). Treat zero returns as gains (their value is 0 anyway). Each pair's weight is +/-1/6 or 0, so total gross is exactly 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-prospect-theory-xu-2026 --match yes` (or `--match no --note "..."`)

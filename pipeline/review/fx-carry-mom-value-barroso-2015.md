# Optimal Currency Portfolios: Carry, Momentum and Value Reversal Combined (`fx-carry-mom-value-barroso-2015`)

- Outcome: **published** on 2026-11-30 (AI-generated, unverified)
- Paper: Beyond the Carry Trade: Optimal Currency Portfolios (Pedro Barroso, Pedro Santa-Clara, 2015). https://doi.org/10.1017/s0022109015000460
- Found by: openalex (`doi:10.1017/s0022109015000460`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a currency portfolio that combines carry, momentum and value reversal. Momentum and reversal come straight from prices, and carry can be approximated from currency ETFs, whose adjusted prices accrue foreign deposit interest, by comparing them with Yahoo spot FX rates. The paper's estimated parametric policy and long lookbacks are replaced by documented standard simplifications.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Spot tickers (EURUSD=X, JPY=X, GBPUSD=X, CHF=X, AUDUSD=X, CAD=X) are signal-only: always return weight 0 for them. Inversion: JPY=X, CHF=X and CAD=X are quoted as foreign units per USD, so S = 1/quote; EURUSD=X, GBPUSD=X and AUDUSD=X are already USD per foreign unit. Yahoo FX series sometimes have gaps or glitch values. Replace non-positive values with NaN and forward-fill with limit=5 on the session index. If a required point in a window is still NaN after that, mark the currency ineligible for this rebalance. Index arithmetic, with the last row as t (position -1): momentum uses positions -1 and -64; the carry recent window is positions -21..-1; the carry old window is positions -273..-253 (21 rows each); reversal uses positions -1 and -631. So at least 631 rows are needed. On early dates with insufficient history, return all-zero weights (cash). Standardize with numpy std ddof=0 over eligible currencies only, and set z to 0 when std is 0 or NaN. Composite = simple mean of the three z-scores. Weights = C / sum(|C|), so gross is exactly 1 and net is about 0. Use log prices for G and REV. Deterministic; numpy/pandas only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-carry-mom-value-barroso-2015 --match yes` (or `--match no --note "..."`)

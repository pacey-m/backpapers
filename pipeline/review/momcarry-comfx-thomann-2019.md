# Momentum and Carry Composite on Commodity and Currency Futures (`momcarry-comfx-thomann-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Factor-based tactical bond allocation and interest rate risk management (Andreas Thomann, 2019). https://doi.org/10.21314/jois.2019.112
- Found by: openalex (`doi:10.21314/jois.2019.112#momentum-and-carry-composite-on-commodity-and-currency-futur`); text used: abstract only (no open full text)
- One of several strategies in this paper: Momentum and carry composite on commodity and currency futures: Monthly, for each of CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6A=F and 6C=F, average the sign of the 12-month return and the sign of the roll yield. Go long or short in proportion to that composite, with equal risk budgets and gross exposure capped.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The momentum and carry signals need only daily futures prices and roll yields, which the engine provides. Applying them to commodity and currency futures is our own extension of an abstract-only bond study, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the daily history by taking the last available row of each calendar month; the decision date is the current month-end, so compare element -1 with element -13. Compute daily returns as ratios of consecutive back-adjusted closes per market, dropping missing values for that market only. Use the engine's roll-yield input for the decision date, and treat NaN as a carry signal of 0 (the composite is then half the momentum sign). Apply the gross cap after all weights are computed. Return a weight for every instrument, including zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momcarry-comfx-thomann-2019 --match yes` (or `--match no --note "..."`)

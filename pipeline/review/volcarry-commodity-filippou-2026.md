# Commodity Carry That Reverses on Volatility Surprises (`volcarry-commodity-filippou-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Economic Fundamentals and Short-Run Exchange Rate Prediction: A Machine-Learning Perspective (Ilias Filippou, David E. Rapach, Mark Taylor, Guofu Zhou, 2026). https://doi.org/10.1017/s0022109026103391
- Found by: openalex (`doi:10.1017/s0022109026103391#volatility-conditioned-commodity-carry`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/CDC0098EA9A18DB84D02F84899711227/S0022109026103391a.pdf/div-class-title-economic-fundamentals-and-short-run-exchange-rate-prediction-a-machine-learning-perspective-div.pdf), read in memory, references and proofs removed (12,327 characters)
- One of several strategies in this paper: Volatility-conditioned commodity carry: Apply the same idea to commodity futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F): monthly, long the highest and short the lowest roll-yield markets, scaling the position down and then reversing it as the surprise in average commodity volatility rises.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea that carry weakens and turns against the investor when volatility jumps can be tested with daily commodity futures prices and roll yields. It is our extension of the paper's currency finding to a different asset class, so it is a loose test and not a near-copy of the currency entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute log returns as log(p_t / p_{t-1}) only where both back-adjusted prices are positive; otherwise treat that market's return as missing for the day. Do not forward-fill missing prices into zero returns. Group by calendar month of the session date. The first month in the history window is usually partial, so drop it before taking the latest 30 months. The month of the decision date counts as complete, because decisions are on its last session. Break ties in roll yield by the order of the universe list. If the residual standard deviation is zero or not finite, set z = 0. When m = 0, return all-zero weights. When m < 0, the high-roll-yield basket is short and the low-roll-yield basket is long.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volcarry-commodity-filippou-2026 --match yes` (or `--match no --note "..."`)

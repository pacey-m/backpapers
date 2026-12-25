# Cross-Asset Futures Momentum with Volatility Stops (`futures-momstop-feng-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Governed Self-Evolution for Autonomous Investing: A Multi-Agent LLM System with an Invariant Core (Yebo Feng, Jingyang Dai, Liangrui Pan, Nelson Lau, Jiahua Xu, Yang Liu, 2026). https://arxiv.org/abs/2610.30557
- Found by: arxiv (`arxiv:2610.30557#futures-momentum-with-volatility-stops`); text used: arXiv HTML (https://arxiv.org/html/2610.30557), references and proofs removed (8,088 characters)
- One of several strategies in this paper: Futures momentum with volatility stops: The same weekly rule on futures: rank equity-index, Treasury, energy, metal, grain, livestock and currency futures (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6A=F and similar) by 126-day return skipping 5 days. Go long the strongest and short the weakest, with a close-based volatility stop on each position.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The weekly momentum-plus-stop rule needs only daily closes, so it can be moved to a long-short book of futures across four asset classes. This gives returns distinct from the stock version, although the paper never tests it on futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only ratios of the adjusted series for the stop: price[today]/price[entry date]. Do not compare against a stored entry price level, because back-adjustment can shift levels. Take the entry date from the engine's position information. If the entry date is not in the price index, use the last session on or before it.

The 14 returns for the stop distance end at the session immediately before the entry date.

Break ranking ties by ticker name so the result is deterministic. Long and short sets cannot overlap when at least 10 markets are eligible.

On the first call, with no positions, do nothing until the first rebalance day.

If a price is missing or non-positive on the current session for a held market (for example crude oil in April 2020), skip its stop check that day and keep the position. Compute returns only from positive prices.

On a rebalance day, evaluate stops on the existing positions first, then build the new targets. A market stopped that day gets 0 whatever its new rank.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-momstop-feng-2026 --match yes` (or `--match no --note "..."`)

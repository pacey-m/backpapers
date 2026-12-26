# Reward-to-Risk Timing Across Futures Markets (`rrt-futures-tavares-2020`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: It’s all in the timing again: simple active portfolio strategies that outperform naïve diversification in the cryptocurrency market (Ricardo de Souza Tavares, João F. Caldeira, Gerson de Souza Raimundo Júnior, 2020). https://doi.org/10.1080/13504851.2020.1859446
- Found by: openalex (`doi:10.1080/13504851.2020.1859446#reward-to-risk-timing-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Reward-to-risk timing across futures: Monthly, long-only weights proportional to the positive part of each market's trailing 12-month mean daily return divided by its variance (cash if none is positive), on futures across asset classes: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Reward-to-risk timing needs only trailing daily returns, so it can be tested directly on the listed futures. Its multi-asset futures universe makes it distinct from an entry built on cryptocurrencies or stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 253 rows of closes to form 252 returns. Do not forward-fill over long gaps; compute returns with no implicit filling and drop NaN or infinite values per market before taking the mean and variance. A market needs at least 240 valid returns. On the first decision, the same rule applies with no special handling. Return all 14 tickers on every rebalance, with 0 for those not held.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rrt-futures-tavares-2020 --match yes` (or `--match no --note "..."`)

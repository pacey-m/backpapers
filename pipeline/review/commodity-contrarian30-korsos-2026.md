# 30-Day Contrarian Spread in Commodity Futures (`commodity-contrarian30-korsos-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Dirichlet Portfolio Model: Uncovering the Hidden Composition of Hedge Fund Portfolios (Laszlo Frank Korsos, 2026). https://doi.org/10.48550/arxiv.2612.37082
- Found by: openalex (`arxiv:2612.37082#commodity-futures-30-day-contrarian-spread`); text used: arXiv HTML (https://arxiv.org/html/2612.37082), references and proofs removed (11,374 characters), cut to the first 200,000 of 201,027 characters
- One of several strategies in this paper: Commodity futures 30-day contrarian spread: Apply the same contrarian tilt to commodity futures (CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, KT=F, YO=F). Weights are proportional to minus each market's 30-session summed return less the cross-market average, scaled to gross exposure 1 and rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's 30-day contrarian tilt needs only daily returns, so it can be tested directly as a long-short spread on commodity futures. The different asset class keeps it distinct from the main entry, although the paper itself used the rule only on equity sectors, to build a simulated portfolio.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take the last 31 rows of the price window and compute simple returns price[t]/price[t-1]-1 without forward-filling. A market with any NaN in those 31 rows is ineligible on that date. R_i is the arithmetic sum of the 30 returns, not the compounded return. Return a full set of target weights on every session, with zeros for ineligible markets. No volatility scaling and no per-market cap.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-contrarian30-korsos-2026 --match yes` (or `--match no --note "..."`)

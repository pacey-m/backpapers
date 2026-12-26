# Momentum, Reversal and Low-Volatility Composite on Futures (Long-Short) (`futures-price-composite-an-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: StockASkill: A Local-First AgentSkill for Intelligent Stock Selection (安向京, Zhibin Jiao, Aiting Chen, 2026). https://doi.org/10.48550/arxiv.2611.09528
- Found by: openalex (`arxiv:2611.09528#price-factor-composite-on-futures-long-short`); text used: arXiv HTML (https://arxiv.org/html/2611.09528), references and proofs removed (3,879 characters)
- One of several strategies in this paper: Price-factor composite on futures, long-short: Each month, rank equity-index, Treasury, energy, metal, grain, livestock and currency futures (for example ES=F, ZN=F, CL=F, GC=F, ZC=F, LE=F, 6E=F) on the average of the 6-month-skip-1-month momentum, 1-month reversal and low-volatility scores. Go long the top third and short the bottom third with inverse-volatility weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's price-only factors (skip-month momentum, one-month reversal and low volatility) can be computed from daily futures prices and traded long-short across asset classes. This is a loose transfer of a stock-selection score to another market, as this entry requires.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop NaNs per market before indexing: with the series s, momentum = s.iloc[-22]/s.iloc[-127]-1, reversal = s.iloc[-1]/s.iloc[-22]-1, and volatility = std(ddof=1) of the last 250 pct_change values times sqrt(250). The normal CDF is 0.5*(1+math.erf(z/math.sqrt(2))). If a measure's clipped standard deviation is zero or its median absolute deviation is zero, skip the clipping in the MAD-zero case and set z = 0 in the zero-std case. Exclude markets with zero or non-finite volatility. Break score ties by the order of the instruments list, using a stable sort. Return zero weight for every unselected market so old positions are closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-price-composite-an-2026 --match yes` (or `--match no --note "..."`)

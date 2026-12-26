# Price-Factor Stock Selection with a Breadth Regime Filter and Trailing Stop (`stockaskill-an-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: StockASkill: A Local-First AgentSkill for Intelligent Stock Selection (安向京, Zhibin Jiao, Aiting Chen, 2026). https://doi.org/10.48550/arxiv.2611.09528
- Found by: openalex (`arxiv:2611.09528`); text used: arXiv HTML (https://arxiv.org/html/2611.09528), references and proofs removed (3,879 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's stock selector mixes fundamental and price factors, and its momentum, short-term reversal and low-volatility factors, breadth-based exposure rule, optimiser and trailing stop can all be computed from daily closes. It can be tested on point-in-time S&P 500 members as a loose, price-only proxy of the China A-share test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.48, annual return: 0.1842, annual vol: None
- Where: Table 4, 'Momentum Enhanced' preset (CAGR >= 15%, MDD <= 12%), 2018 to October 2024, CSI 300 + CSI 500 stocks with the full 7+1 factor model.

## Notes from extraction to coding
- Selection-day test: the month of the last index value differs from the month of the one before it. At the start of the backtest, stay in cash until the first selection day.
- Compute z-scores and Phi with math.erf. If a standard deviation is zero, set z to 0.
- Optimiser: numpy only. Use projected gradient ascent with backtracking on the set {sum w = 1, 0 <= w <= 0.2}, projecting by bisection on the shift. Start at equal weights, use at most 500 iterations and a fixed tolerance.
- Ledoit-Wolf: use the standard 2004 scaled-identity shrinkage intensity, clipped to [0, 1].
- Drawdown scaling: bisect on s in [0, 1]. The path starts at 1, and the initial value counts as a peak.
- Trailing stop: the peak is the maximum close from the position's entry date to today. On a stop day, keep the other positions at their current target weights. A held stock that has left the index or has no price gets zero at the next selection day.
- If fewer than 10 stocks are eligible, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stockaskill-an-2026 --match yes` (or `--match no --note "..."`)

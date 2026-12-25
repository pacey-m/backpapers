# One-Day Cross-Sectional Reversal in S&P 500 Stocks (`sp500-daily-contrarian-han-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Sparse Autoencoders as Implicit Diversification Regularisers for Cross-Sectional Cryptocurrency Returns (Weijia Han, Lisha Qu, 2026). https://arxiv.org/abs/2610.39205
- Found by: arxiv (`arxiv:2610.39205#s-p-500-daily-cross-sectional-contrarian`); text used: arXiv HTML (https://arxiv.org/html/2610.39205), references and proofs removed (5,979 characters)
- One of several strategies in this paper: S&P 500 daily cross-sectional contrarian: Each day, rank S&P 500 members by that day's return. Go long the bottom quintile and short the top quintile, equal-weighted with each leg at gross 1, and rebalance daily; the paper's equity transfer check uses 200 large constituents.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only daily closes of S&P 500 members, which the engine has point-in-time. It trades individual US stocks, so it is distinct from the cryptocurrency entry that covers the paper's main strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.46, annual return: None, annual vol: None
- Where: Section 4.5, text: naive contrarian Sharpe in the equity five-fold walk-forward (200 S&P 500 stocks). Pre-cost, with same-close entry. The paper does not state the return scale for this figure; it is probably the rank-score scale, so it is not directly comparable with a money-return Sharpe.

## Notes from extraction to coding
Use only the last two rows of the price window, with no forward-filling, restricted to that date's member columns. Winsorising and the rank-to-normal transform in the paper do not change quintile membership, so skip them. To make the tie-break deterministic, order the columns by ticker and then apply a stable sort on returns. Make sure floating-point rounding does not push gross exposure above 2 (for example, scale each leg by 1 - 1e-9). Return explicit weights every day, never 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sp500-daily-contrarian-han-2026 --match yes` (or `--match no --note "..."`)

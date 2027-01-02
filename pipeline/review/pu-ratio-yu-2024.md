# Price-to-Utility Ratio Quantile Timing for Bitcoin and Litecoin (`pu-ratio-yu-2024`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Bitcoin Gold, Litecoin Silver:An Introduction to Cryptocurrency's Valuation and Trading Strategy (Haoyang Yu, Yutong Sun, Yulin Liu, Luyao Zhang, 2024). https://arxiv.org/abs/2308.00013
- Found by: arxiv (`arxiv:2308.00013`); text used: full text (https://arxiv.org/pdf/2308.00013), read in memory, references and proofs removed (6,422 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper backtests a Price-to-Utility quantile rule on Bitcoin and Litecoin, but the utility measure needs on-chain data: the share of supply transacted each day and the share of coins unmoved for more than a year. Daily exchange prices and volumes do not contain these, and replacing them would create a different signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 3.73, annual return: None, annual vol: None
- Where: Section 3.2 (Results), text around Figs. 6-7: PU-ratio strategy on Bitcoin, 27 December 2013 to 31 May 2022, annualised Sharpe 3.73 with a total ROI of 7016.06%. Litecoin, 7 October 2011 to 31 May 2022: Sharpe 2.51, ROI 2582.20%.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pu-ratio-yu-2024 --match yes` (or `--match no --note "..."`)

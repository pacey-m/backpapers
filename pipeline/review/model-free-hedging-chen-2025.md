# Model-Free Hedge Trades on Forward-Start Options (`model-free-hedging-chen-2025`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Empirical Analysis of the Model-Free Valuation Approach: Hedging Gaps, Conservatism, and Trading Opportunities (Zixing Chen, Yihan Qi, Shanlan Que, Julian Sester, Xiao Zhang, 2025). https://arxiv.org/abs/2508.16595
- Found by: arxiv (`arxiv:2508.16595`); text used: full text (https://arxiv.org/html/2508.16595), read in memory, references and proofs removed (9,667 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a trade between exotic forward-start-type options and their model-free super- or sub-hedges. Both the entry signal and the positions require historical stock call option quotes, which are not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.11, annual return: None, annual vol: None
- Where: Table 4, test period (Oct 2020 to Dec 2022), column c = 1%, the smallest threshold with any trades. Exotic option prices are simulated from a calibrated Heston model. The table's return and volatility figures are left out because their units are not stated clearly.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review model-free-hedging-chen-2025 --match yes` (or `--match no --note "..."`)

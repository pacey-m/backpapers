# Weekly Johansen Cointegration Basket of Bitcoin-Priced Crypto Contracts (`johansen-crypto-basket-tadi-2021`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Evaluation of Dynamic Cointegration-Based Pairs Trading Strategy in the Cryptocurrency Market (Masood Tadi, Irina Kortchmeski, 2021). https://arxiv.org/abs/2109.10662
- Found by: arxiv (`arxiv:2109.10662#weekly-johansen-cointegration-basket`); text used: full text (https://arxiv.org/html/2109.10662), read in memory, references and proofs removed (4,771 characters)
- One of several strategies in this paper: Weekly Johansen cointegration basket: The paper's second scenario: each week a Johansen test on bitcoin-priced assets builds the basket with the shortest half-life, traded on minute bars with a half-life-based Z-score window and 2/1 thresholds, rebalanced weekly. Only the assets built from BTC, ETH and LTC are available intraday, so it is a loose copy of the nine-asset basket.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The weekly Johansen basket combines nine BitMEX contracts on 1-minute bars, and intraday data exist here for only BTC, ETH and LTC, so the authors' basket cannot be built. The paper's fixed-pair tests are a different strategy from the one requested for this entry and are not substituted for it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 7.94, annual return: None, annual vol: None
- Where: Section 7, text after Figure 7: second scenario (nine-asset Johansen basket, 39 trading weeks from December 2018), zero risk-free rate. The paper does not say how the Sharpe ratio or its 24.7% standard deviation is annualised.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules use hourly closes and hourly decisions, labelled our choice. The paper (Data Source) uses minute closes for the cointegration test, half-life, Z-score and signals, and 1-minute bars are available here. Run formation, theta, window N, entries and exits on minute bars, deciding every minute and filling the next. (the paper: "the minute-binned close price is used to calculate cointegration tests")

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review johansen-crypto-basket-tadi-2021 --match yes` (or `--match no --note "..."`)

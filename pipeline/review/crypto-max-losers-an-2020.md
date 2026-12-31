# Crypto Lottery (MAX) Spread among Coins Held at a Loss (`crypto-max-losers-an-2020`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Lottery-Related Anomalies: The Role of Reference-Dependent Preferences (Li An, Huijun Wang, Wang Jian, Jianfeng Yu, 2020). https://doi.org/10.1287/mnsc.2018.3205
- Found by: openalex (`doi:10.1287/mnsc.2018.3205#crypto-max-among-losers`); text used: full text (https://doi.org/10.24149/gwp259), read in memory, references and proofs removed (9,230 characters)
- One of several strategies in this paper: Crypto MAX among losers: Monthly on large crypto pairs (BTC-USD, ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD, DOGE-USD, LINK-USD and similar): among coins trading furthest below their estimated reference price, go long those with the lowest maximum daily return of the past month and short those with the highest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's lottery spread among stocks in loss (long low-MAX, short high-MAX within the lowest capital-gains-overhang group) is the strategy asked for, and it can be applied to crypto pairs. Turnover is not in our data, so the reference price has to use a constant turnover, which makes this a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, data description); our own choice: 52-week minimum history, minimum of 10 eligible coins, crypto universe
- Rule 2: found in the paper (Section 2.1.1, Capital Gains Overhang); our own choice: constant turnover of 0.016, 99-week window, 7-day steps
- Rule 3: found in the paper (Appendix II, CGO definition)
- Rule 4: found in the paper (Section 2.1.2, Lottery Measures)
- Rule 5: found in the paper (Section 2.3, conditional sorting paragraph); our own choice: rounding of group size
- Rule 6: found in the paper (Section 2.3, Table 2 discussion); our own choice: at least one coin per leg; conditional rather than independent sort
- Rule 7: found in the paper (Table 2 and Table 3 captions); our own choice: equal weights and 50% per leg

## Notes from extraction to coding
Use only the data up to the decision date. With d at row index -1, P(n) is the row at index -1-7n (calendar-day rows). T is the largest n <= 99 such that prices exist for all of 1..n (forward-fill isolated gaps of a few days first), and the coin needs T >= 52. Daily returns for MAX include the return from the previous month's last close to the first day of the month. Round half up for group sizes. Break ties by ticker name. With 10 to 25 eligible coins the CGO group has 2 to 5 coins and each leg has 1 coin. The two legs can never overlap because the group has at least 2 coins. Return weights of 0 for all other coins so old positions are closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-max-losers-an-2020 --match yes` (or `--match no --note "..."`)

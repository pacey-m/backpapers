# China Equity ETF 12-Month Winner-Minus-Loser Persistence Proxy (`china-etf-12m-persistence-ls-rao-2017`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Emerging market mutual fund performance: evidence for China (Zia-ur-Rehman Rao, Muhammad Zubair Tauni, Amjad Iqbal, Muhammad Umar, 2017). https://doi.org/10.1108/jabs-10-2015-0176
- Found by: openalex (`doi:10.1108/jabs-10-2015-0176`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's persistence test (buy last year's best funds, sell the worst, rebalance yearly) cannot use Chinese mutual fund data. It can be approximated by a winners-minus-losers sort on 12-month returns across China-focused ETFs, so I implemented it as a loose proxy from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rebalance is M, but only trade on the December decision date; return 'no change' in other months. Before the first December with 252 sessions of history for at least 6 ETFs, hold cash. ECNS and some other ETFs may have sparse or late history, so if fewer than 6 ETFs have a full lookback, still rank the available ones and go long the top 3 and short the bottom 3 only when at least 6 are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review china-etf-12m-persistence-ls-rao-2017 --match yes` (or `--match no --note "..."`)

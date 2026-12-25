# Next-Day Trend Chasing in Bitcoin, Ether and Litecoin (`crypto-daily-chase-griffin-2023`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Investor behavior over the rise and fall of Nasdaq (John M. Griffin, Jeffrey H. Harris, 2023). https://doi.org/10.57912/23890632
- Found by: openalex (`doi:10.57912/23890632#next-day-trend-chasing-in-crypto`); text used: abstract only (no open full text)
- One of several strategies in this paper: Next-day trend chasing in crypto: Apply the same one-day sign rule to BTC-USD, ETH-USD and LTC-USD in equal weights (long after an up UTC day, short after a down one), using intraday crypto data with a decision at "close-1" each calendar day.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned one-day sign rule needs only BTC-USD, ETH-USD and LTC-USD prices, which the intraday crypto data provide. It is a loose transfer of the paper's Nasdaq finding to a different market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision time is "close-1" only, every calendar day. Today's price is the close of the latest bar fully available at 23:59 UTC; use a bar size fine enough to give it (1-minute bars if needed, not the last completed 60-minute bar, which would end at 23:00). The reference price is the last close of the previous UTC day for the same coin. Never use any bar after the decision time. If the previous day has no bars for a coin (data gap), give that coin weight 0; do not reach further back. On the first day with no previous day in the window, return 0 for all coins. Always return the full target weights for all three coins (no 'no change').

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-daily-chase-griffin-2023 --match yes` (or `--match no --note "..."`)

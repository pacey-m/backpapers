# Stock Microblog Agreement Stock Picking (S&P 100) (`microblog-sentiment-intraday-li-2018`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: More than just Noise? Examining the Information Content of Stock Microblogs on Financial Markets (Ting Li, Jan van Dalen, Pieter Jan van Rees, 2018). https://doi.org/10.1057/s41265-016-0034-2
- Found by: openalex (`doi:10.1057/s41265-016-0034-2#microblog-agreement-stock-picking`); text used: full text (https://web.archive.org/web/2id_/https://pure.eur.nl/ws/files/47748875/REPUB_98399.pdf), read in memory, references and proofs removed (5,887 characters)
- One of several strategies in this paper: Microblog agreement stock picking: Each day at the open, hold the 1 to 5 S&P 100 stocks whose tweets showed the highest buy/sell agreement over the past 1 to 7 days, long only. It needs the same tweet data as the main strategy.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper does state and back-test a long-only daily rule that picks S&P 100 stocks by tweet agreement. The signal needs the text of stock microblog messages classified as buy, hold or sell, which daily or intraday price data cannot supply.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review microblog-sentiment-intraday-li-2018 --match yes` (or `--match no --note "..."`)

# Up-and-Down Persistency: Daily Reversal on US, UK, Italian and German Equities (`upd-daily-reversal-biondo-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Are Random Trading Strategies More Successful than Technical Ones? (Alessio Emanuele Biondo, Alessandro Pluchino, Andrea Rapisarda, Dirk Helbing, 2013). https://doi.org/10.1371/journal.pone.0068344
- Found by: openalex (`doi:10.1371/journal.pone.0068344#up-and-down-persistency-daily-reversal-on-four-equity-indexe`); text used: full text (https://arxiv.org/html/1303.4351), read in memory, references and proofs removed (8,285 characters)
- One of several strategies in this paper: Up-and-Down Persistency daily reversal on four equity indexes: The paper's UPD rule: each day, take the opposite side of the previous day's index move (short after a rise, long after a fall) on the S&P 500, FTSE All-Share, FTSE MIB and DAX, via SPY, EWU, EWI and EWG. Rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its Up-and-Down Persistency (UPD) rule in full (predict tomorrow's direction as the opposite of today's) on four equity indexes, and it can be tested on US-listed country ETFs with a decision just before the close.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Detrended Analysis of the Index Time Series); our own choice: ETF proxies and equal 25% sleeves
- Rule 2: found in the paper (Section 4, Results of Empirically Based Simulations); our own choice: Deciding one minute before the close
- Rule 3: found in the paper (Section 3, strategy 4 (UPD)); our own choice: Position size of 25% per market
- Rule 4: our own choice: Flat after an unchanged day
- Rule 5: found in the paper (Section 4, Results of Empirically Based Simulations); our own choice: Filling at the close

## Notes from extraction to coding
Call once per session at "close-1", which also covers half days. The previous close is the last price of the prior session in the same intraday series. The latest price is the close of the last completed bar at decision time (1-minute bars). Return all four weights on every call. If an ETF has no price today or no previous close, give it weight 0. Compare the raw sign of the difference with no tolerance band. On an ex-dividend date, use a dividend-adjusted previous close if the data provides one; otherwise use it as is.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review upd-daily-reversal-biondo-2013 --match yes` (or `--match no --note "..."`)

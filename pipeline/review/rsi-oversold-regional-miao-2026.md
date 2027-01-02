# RSI(14) Oversold Bounce on US, China, Hong Kong and European Equity ETFs (`rsi-oversold-regional-miao-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Accessibility-Driven Consensus in Trading Signals: A Strict Intersection Approach from Global Financial Apps (Xiang Miao, 2026). https://doi.org/10.32629/memf.v7i6.5722
- Found by: openalex (`doi:10.32629/memf.v7i6.5722#rsi-14-oversold-mean-reversion`); text used: full text (https://en.front-sci.com/index.php/memf/article/view/5722/5993), read in memory, references and proofs removed (3,054 characters)
- One of several strategies in this paper: RSI(14) oversold mean reversion: On SPY, ASHR, EWH and VGK daily, buy when the 14-day RSI falls below 30 and exit when it rises above 50.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states this rule with explicit entry and exit thresholds, though it reports no backtest or returns for it, and it was requested as a separate entry. It is a mean-reversion signal, distinct from the moving-average crossovers and the stock-level one-month reversal already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 498); our own choice: The four ETF tickers and the equal 25% slices; the paper names only the regions.
- Rule 2: found in the paper (Section 3, p. 498); our own choice: Wilder smoothing, its seeding and the zero-loss cases.
- Rule 3: found in the paper (Table 2, p. 499, RSI Oversold row); our own choice: Position size of 25% per ETF and strict inequality on the daily level.
- Rule 4: found in the paper (Table 2, p. 499, RSI Oversold row); our own choice: No stop-loss or time limit is added, and the released slice stays in cash.
- Rule 5: our own choice: Daily checking, next-close execution, trading only on state changes, cash for unused capital and the expected time out of the market.

## Notes from extraction to coding
Compute the RSI recursively on each ETF's full non-missing close history up to the decision date (prices start in 2015, so the seed has long washed out by 2018). Take each slice's current state from the held position (weight > 0 means held). At the first decision all slices are flat, so a slice is entered only if its RSI is below 30 on that date or later; do not replay earlier signals. Comparisons are strict (< 30, > 50). If an ETF has no close on the decision date or fewer than 15 closes, leave its slice unchanged. When any slice changes state, return the full weight dictionary (0.25 for every slice held after the change, 0 for the rest); if none changes, return no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-oversold-regional-miao-2026 --match yes` (or `--match no --note "..."`)

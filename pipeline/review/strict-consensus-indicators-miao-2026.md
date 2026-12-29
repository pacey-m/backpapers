# RSI(14) Oversold Mean Reversion in Four Equity Markets (`strict-consensus-indicators-miao-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Accessibility-Driven Consensus in Trading Signals: A Strict Intersection Approach from Global Financial Apps (Xiang Miao, 2026). https://doi.org/10.32629/memf.v7i6.5722
- Found by: openalex (`doi:10.32629/memf.v7i6.5722#rsi-14-oversold-mean-reversion`); text used: full text (https://en.front-sci.com/index.php/memf/article/view/5722/5993), read in memory, references and proofs removed (3,054 characters)
- One of several strategies in this paper: RSI(14) oversold mean reversion: On SPY, ASHR, EWH and VGK daily, buy when the 14-day RSI falls below 30 and exit when it rises above 50.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's Table 2 defines an RSI Oversold model (RSI(14) below 30 to enter, above 50 to exit), which needs only daily closes. The paper names four equity markets but no instruments or weights, so we use one ETF per market in equal slices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 498); our own choice: The four ETF proxies, equal 25% slices, long or cash only
- Rule 2: found in the paper (Section 3, p. 498); our own choice: Wilder's smoothing and its seeding
- Rule 3: found in the paper (Section 4, Table 2); our own choice: Treating the condition as a level rather than a crossing follows the table, which marks no cross for this model
- Rule 4: found in the paper (Section 4, Table 2)
- Rule 5: found in the paper (Section 4, p. 499); our own choice: Daily evaluation, trading only on signals, resetting weights to 25%, starting in cash

## Notes from extraction to coding
Compute RSI separately per ETF on its non-missing closes within the history passed in (up to about 700 sessions). Require at least 15 closes, otherwise give no signal. If both average gain and average loss are zero, give no signal. Determine whether a slice is held from the current positions, not by replaying past signals. Return 'no change' when the set of held ETFs would not change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review strict-consensus-indicators-miao-2026 --match yes` (or `--match no --note "..."`)

# 5/20-Day Moving Average Crossover on US, China, Hong Kong and European Equities (`strict-consensus-indicators-miao-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Accessibility-Driven Consensus in Trading Signals: A Strict Intersection Approach from Global Financial Apps (Xiang Miao, 2026). https://doi.org/10.32629/memf.v7i6.5722
- Found by: openalex (`doi:10.32629/memf.v7i6.5722`); text used: full text (https://en.front-sci.com/index.php/memf/article/view/5722/5993), read in memory, references and proofs removed (3,054 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper gives explicit entry and exit rules that daily closes can test. It combines no indicators and reports no backtest, so the first fully defined model in its table, the 5/20-day moving-average crossover, is used on its four markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract); our own choice: The specific ETFs and the equal 25% slices
- Rule 2: found in the paper (Section 3, Indicators)
- Rule 3: found in the paper (Table 2, Dual MA Crossover); our own choice: Position size of 25%
- Rule 4: found in the paper (Table 2, Dual MA Crossover); our own choice: Exit to cash with no short side

## Notes from extraction to coding
State per ETF: long if SMA5 > SMA20, flat if SMA5 < SMA20, unchanged if equal. For the first decision, take the state from the most recent non-equal comparison in the history, so a position is held if the last cross was upward. Return new target weights only on days when at least one ETF's state changes (and on the first decision); otherwise return 'no change' to avoid daily drift trades.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review strict-consensus-indicators-miao-2026 --match yes` (or `--match no --note "..."`)

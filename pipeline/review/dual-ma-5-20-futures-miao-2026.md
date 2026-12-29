# 5/20-Day Moving-Average Crossover on Non-Equity Futures (`dual-ma-5-20-futures-miao-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Accessibility-Driven Consensus in Trading Signals: A Strict Intersection Approach from Global Financial Apps (Xiang Miao, 2026). https://doi.org/10.32629/memf.v7i6.5722
- Found by: openalex (`doi:10.32629/memf.v7i6.5722#5-20-day-crossover-on-multi-asset-futures`); text used: full text (https://en.front-sci.com/index.php/memf/article/view/5722/5993), read in memory, references and proofs removed (3,054 characters)
- One of several strategies in this paper: 5/20-day crossover on multi-asset futures: The paper's 5-day versus 20-day moving-average rule (long while the short average is above, otherwise flat), rebalanced daily on futures outside equities: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's model table defines a 5-day versus 20-day simple moving-average crossover with explicit entry and exit rules, which daily futures closes can test. The paper reports no performance and names no instruments, so the authors' signal is applied unchanged to non-equity futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Models); our own choice: The choice of the twelve futures markets and use of front contracts.
- Rule 2: found in the paper (Section 3, Indicators)
- Rule 3: found in the paper (Table 2, Dual MA Crossover row)
- Rule 4: found in the paper (Table 2, Dual MA Crossover row, exit rule); our own choice: The expected share of time out of the market.
- Rule 5: our own choice: Equal fixed one-twelfth slices, no redistribution and no volatility scaling.
- Rule 6: our own choice: Daily evaluation, next-close execution and trading only when a state changes.

## Notes from extraction to coding
The position state can be computed statelessly: for each market take d = SMA5 - SMA20 over the history and use the sign of the most recent non-zero d (long if positive, flat if negative or if no non-zero value exists). Treat differences within floating-point noise as zero. Compute averages on each market's own non-missing closes, and require at least 20 of them; otherwise the market is flat. For the no-change test, compare today's vector of states with the vector computed from history excluding today. On the first decision, set the target weights even if the states did not change (for example when no positions are held but some market should be long).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dual-ma-5-20-futures-miao-2026 --match yes` (or `--match no --note "..."`)

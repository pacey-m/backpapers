# Large-Run Spillover Between Paired Commodity Futures (`draw-spillover-commodities-schwill-2018`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Entropy Analysis of Financial Time Series (Stephan Schwill, 2018). https://arxiv.org/abs/1807.09423
- Found by: arxiv (`arxiv:1807.09423#large-draw-spillover-in-commodity-futures`); text used: arXiv HTML (https://arxiv.org/html/1807.09423), references and proofs removed (12,277 characters), cut to the first 200,000 of 240,104 characters
- One of several strategies in this paper: Large-draw spillover in commodity futures: The same large-draw lead-lag rule applied to closely linked futures pairs (GC=F with SI=F, CL=F with BZ=F, ZC=F with ZW=F): a large run in one market sets a same-direction position in its partner for a few days, checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's finding that large runs in one market carry information about large runs in a linked market can be turned into a daily long-short rule on commodity futures pairs. It uses different instruments from the main currency-based entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each market's series on its own non-NaN prices (drop NaN before taking returns), then take 'sessions t, t-1, t-2' as the leader's last three valid sessions up to the decision date. Each of those three sessions gets its own 500-return window and thresholds ending at that session. Zero returns at the very start of a window, before any non-zero return, can be ignored. Comparisons with the thresholds are strict (> and <). If the follower has no price yet, give it weight 0. Return all six weights every day, including zeros; the function is stateless.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review draw-spillover-commodities-schwill-2018 --match yes` (or `--match no --note "..."`)

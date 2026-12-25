# Weekly Contrarian Long-Short in S&P 500 Stocks (`weekly-contrarian-conrad-1998`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: An Anatomy of Trading Strategies (Jennifer S. Conrad, Gautam Kaul, 1998). https://doi.org/10.1093/rfs/11.3.489
- Found by: openalex (`doi:10.1093/rfs/11.3.489#weekly-contrarian-in-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Weekly contrarian in stocks: On S&P 500 members, rebalanced weekly: weight each stock by minus its past one-week return relative to the cross-sectional average (long losers, short winners), scaled to 100% long and 100% short, and hold for one week.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The one-week relative-return contrarian rule needs only daily closes of individual stocks, which the S&P 500 point-in-time universe provides. Its weekly holding period and reversal signal make it distinct from a medium-horizon momentum entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find the previous week's last session from the price index: the latest date whose ISO (year, week) differs from that of the decision date (i.e. is earlier). Do not forward-fill missing closes; a stock with NaN on either date is excluded. Restrict to the columns that are members on the decision date (excluding any non-member extras; there are none here). Compute the mean over eligible stocks only. No winsorising or filtering of extreme returns. Always return a full target (zero for all other names) so that old positions are closed. Before the first previous-week close exists, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekly-contrarian-conrad-1998 --match yes` (or `--match no --note "..."`)

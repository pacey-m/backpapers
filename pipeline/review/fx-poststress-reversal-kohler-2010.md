# Post-Stress Currency Rebound in the G10 (`fx-poststress-reversal-kohler-2010`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Exchange Rates During Financial Crises (Marion Kohler, 2010). https://www.bis.org/publ/qtrpdf/r_qt1003f.htm
- Found by: openalex (`title:exchange rates during financial crises#post-crisis-currency-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Post-crisis currency reversal: After a G10 currency volatility spike subsides, buy the three currencies that fell most against the dollar during the stress episode and short the three that held up best, holding for about six months. Uses the nine G10 USD pairs with weekly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's finding that crisis-driven currency moves later reversed can be turned into an event-triggered long-short rule on G10 daily rates. The volatility trigger, ranking window and holding period are our own assumptions, and the signal differs from a carry or calendar rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the whole state machine from the price window on every call, so no state is stored between calls. Compute log returns on the dollar-value series. V first exists after 21 returns, and thresholds need a further 260 values, so at least 282 price rows are needed for the first testable day; return all-zero weights if there are fewer. If s is so early in the window that the close 21 sessions before s is missing, use the earliest available close. If an episode is already under way at the first replayed day, treat that day as its onset. A new episode can start no earlier than the day after e. 'Sessions since e' is the index of the decision date minus the index of e (hold while < 130). A basket is cancelled simply because the replay is in the stress state on the decision date. If a new episode both started and ended between two weekly decisions, use the newer basket. Return explicit zeros (not 'no change') when flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-poststress-reversal-kohler-2010 --match yes` (or `--match no --note "..."`)

# Customer Momentum Across Supplier and Customer Industries (`customer-momentum-cohen-2008`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Economic Links and Predictable Returns (Lauren H. Cohen, Andrea Frazzini, 2008). https://doi.org/10.1111/j.1540-6261.2008.01379.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2008.01379.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Firm-level customer links come from accounting disclosures that are not available, but the core idea (suppliers react late to their customers' returns) can be tested with fixed supplier and customer industry ETF pairs. This is a loose proxy and is marked low confidence.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last available close in each calendar month of the history passed in; on a rebalance date the last row is the current month-end. A customer return needs both month-end closes. A supplier is valid only if all its customers have a return and the supplier itself has a price on the decision date. Sort by (-signal, ticker); the longs are the first 2 and the shorts are the last 2. Return explicit zero weights for every other ticker.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review customer-momentum-cohen-2008 --match yes` (or `--match no --note "..."`)

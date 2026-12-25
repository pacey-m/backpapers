# Sell in May on US ESG Equities (`esg-sell-in-may-pavlova-2022`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Sell-in-May effect in ESG indices (Ivelina Pavlova, Jeff Whitworth, Maria Eugenia De Boyrie, 2022). https://doi.org/10.1108/mf-12-2021-0590
- Found by: openalex (`doi:10.1108/mf-12-2021-0590`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The Sell-in-May rule depends only on the calendar, so it can be tested on US-listed ESG equity ETFs with daily prices. Only the abstract is available, so the details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Monthly rebalance. Use the month of the decision date: if it is in {10, 11, 12, 1, 2, 3}, return {DSI: 0.5, NUSC: 0.5}, otherwise zero weights. No warm-up is needed beyond having a price. On the first decision date, apply the same month rule, so a backtest starting in January 2018 is invested straight away.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review esg-sell-in-may-pavlova-2022 --match yes` (or `--match no --note "..."`)

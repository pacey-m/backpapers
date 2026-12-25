# Long-Short Global Sector Allocation with Momentum and Sell-in-May (`gtsa-doeswijk-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Global Tactical Sector Allocation: A QuantitativeApproach (Ronald Q. Doeswijk, Pim van Vliet, 2011). https://doi.org/10.3905/jpm.2011.38.1.029
- Found by: openalex (`doi:10.3905/jpm.2011.38.1.029`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract names price momentum (1-month and 12-1 month) and the sell-in-May seasonal as the successful price-only signals and describes a long-short combination of them, which can be tested with global sector ETFs. Earnings revisions need analyst data and are left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last available close in each calendar month of the history, including the decision date as the current month. With m[-1] as the current month-end, signal A is m[-1]/m[-2]-1 and signal B is m[-2]/m[-13]-1. Break ranking ties by ticker order in the universe list so results are deterministic. The coming month is (decision month % 12) + 1. All ten ETFs trade from before 2016, but the 700-session window easily covers 13 month-ends.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gtsa-doeswijk-2011 --match yes` (or `--match no --note "..."`)

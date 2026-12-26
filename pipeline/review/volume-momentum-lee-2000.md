# Price Momentum in High-Volume Industries (`volume-momentum-lee-2000`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Price Momentum and Trading Volume (Charles M.C. Lee, Bhaskaran Swaminathan, 2000). https://doi.org/10.1111/0022-1082.00280
- Found by: openalex (`doi:10.1111/0022-1082.00280`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal (momentum among high-volume names) can be approximated with daily bars and volume from the intraday mode on sector and industry ETFs. It is a loose proxy, because stock-level turnover over a survivorship-free universe is not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use rebalance I with one-day bars and a single decision time of "close". Act only when today is the last NYSE session of the month; determine this from the calendar, not from future data.

History: the signal needs 378 sessions plus about 105 more to rebuild the five earlier cohorts. Data start in 2016, so early 2018 may have all six cohorts only just; average whatever cohorts are valid. If the intraday history window is shorter than about 485 sessions, store each month's cohort weights in strategy state instead of recomputing them.

Splits: several of these ETFs have split (for example some Select Sector SPDRs in December 2025). Dollar volume is split-invariant only if close and volume are adjusted consistently. Check how the engine adjusts them. If prices are split-adjusted but volume is not, correct the volume so the ratio does not jump.

Skip ETFs with missing or zero volume over the window. Break ranking ties by ticker order. Every return and volume figure must use only bars up to the cohort's formation date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volume-momentum-lee-2000 --match yes` (or `--match no --note "..."`)

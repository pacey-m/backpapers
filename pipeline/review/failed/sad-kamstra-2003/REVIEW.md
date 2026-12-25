# Seasonal Affective Disorder Cycle: Sweden versus Australia (`sad-kamstra-2003`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Winter Blues: A SAD Stock Market Cycle (Mark J. Kamstra, Lisa A. Kramer, Maurice David Levi, 2003). https://doi.org/10.1257/000282803321455322
- Found by: openalex (`doi:10.1257/000282803321455322`); text used: open-access PDF (https://www.econstor.eu/bitstream/10419/100871/1/wp2002-13.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is purely the calendar (autumn and winter against spring and summer, by hemisphere), and the paper's long-short Sweden versus Australia trade can be tested with two country ETFs that have long daily histories.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.159, annual vol: None
- Where: Working paper (Atlanta Fed 2002-13), Section 4.2 'Trading Strategies': long Sweden and short Australia in northern autumn and winter, reversed in spring and summer; average annual return per dollar invested, about 20 years from the early 1980s, before transaction costs, local index returns without dividends. No Sharpe ratio is given.

## Notes from extraction to coding
Compute x with np.busday_offset(d, 2, roll='backward'). The season test on x uses (month, day) >= (9, 21) or (month, day) <= (3, 20). Compare with the same calculation for the previous date in the price index to detect a switch. The first session of a month is when d's month differs from the previous index date's month. If no position is held (first call), set the target immediately. Return 'no change' on all other days so that there is no daily rebalancing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sad-kamstra-2003 --match yes` (or `--match no --note "..."`)

# Moving-Average Momentum Across Major Currencies (`fxmom-okunev-2003`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do Momentum-Based Strategies Still Work in Foreign Currency Markets? (John Okunev, Derek R. White, 2003). https://doi.org/10.2307/4126758
- Found by: openalex (`doi:10.2307/4126758`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes moving-average momentum rules on major currencies, which can be tested directly with the engine's G10 daily rates and rollover. The exact rule details are filled in from what is widely documented about this paper and from standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end values by grouping the price history by calendar month and taking the last non-missing value; the decision date is the current month's point. Include USD as a synthetic entry with signal 0. The highest and lowest must be different currencies; with the stated tie order, pick the long first and then the short among the rest. Return an explicit zero for every unused pair. Gross exposure never exceeds 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fxmom-okunev-2003 --match yes` (or `--match no --note "..."`)

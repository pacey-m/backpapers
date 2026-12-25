# Dollar Beta Slope Factor in G10 Currencies (`dollar-beta-slope-g10-verdelhan-2017`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Share of Systematic Variation in Bilateral Exchange Rates (Adrien Verdelhan, 2017). https://doi.org/10.1111/jofi.12587
- Found by: openalex (`doi:10.1111/jofi.12587`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a slope factor long high dollar-beta G10 currencies and short low dollar-beta ones, which can be built from daily G10 pair returns. Details are filled with standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Gross exposure 1.0 (+1/6 on each of three longs, -1/6 on each of three shorts). Convert USD-base pairs by flipping signs. Beta window: 36 months of daily weekday returns (~780 sessions); the engine gives at most ~700 sessions, so use the last 700 weekdays. Skip rebalancing until at least 500 days exist. Dollar factor is the equal-weighted mean of the 9 currency returns against USD.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dollar-beta-slope-g10-verdelhan-2017 --match yes` (or `--match no --note "..."`)

# Earnings Momentum via Analyst Forecast Revisions (Culture-Driven Variation) (`earnings-momentum-culture-dou-2016`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Individualism, Uncertainty Avoidance, and Earnings Momentum in International Markets (Paul Y. Dou, Cameron Truong, Madhu Veeraraghavan, 2016). https://doi.org/10.1111/1911-3846.12155
- Found by: openalex (`doi:10.1111/1911-3846.12155`); text used: open-access PDF (https://research-repository.griffith.edu.au/bitstreams/1567b928-56e3-535d-a512-584360565aaf/download), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy ranks individual stocks on 3-month cumulative changes in consensus analyst earnings forecasts, scaled by price. That needs I/B/E/S forecast data, which no free daily price series can approximate. The paper's main contribution is a cross-country regression on cultural indices, not a separate tradable rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review earnings-momentum-culture-dou-2016 --match yes` (or `--match no --note "..."`)

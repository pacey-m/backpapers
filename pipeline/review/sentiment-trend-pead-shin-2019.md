# PEAD Conditioned on Market Sentiment Trend (Korea) (`sentiment-trend-pead-shin-2019`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: The Market Sentiment Trend, Investor Inertia, and Post-Earnings Announcement Drift: Evidence from Korea’s Stock Market (Heejeong Shin, Hyejeong Shin, Su‐In Kim, 2019). https://doi.org/10.3390/su11185137
- Found by: openalex (`doi:10.3390/su11185137`); text used: open-access PDF (https://www.mdpi.com/2071-1050/11/18/5137/pdf?version=1568968606), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy sorts Korean stocks on standardized unexpected earnings (from quarterly EPS) and conditions on a composite Korean market sentiment index built from investor flows, deposits and survey data. Neither the earnings data nor the announcement dates nor the index exist in free daily price series, and Korean stocks are not available in the engine.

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
      `python -m pipeline review sentiment-trend-pead-shin-2019 --match yes` (or `--match no --note "..."`)

# Indian Q4 Results-Season Long (April-May) Proxy (`q4-results-season-india-iqbal-2014`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Seasonal Analysis of Abnormal Returns after Quarterly Earnings Announcements (Iqbal, 2014). https://doi.org/10.5296/ijafr.v4i2.6622
- Found by: openalex (`doi:10.5296/ijafr.v4i2.6622`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's good-news/bad-news sort needs quarterly profit and sales data, which is not available. Its seasonal claim (Q4 results in April-May give positive abnormal returns in India) can be tested as a calendar rule on an Indian equity ETF, so this is a low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Monthly rebalance: weight 1.0 if the decision date's month is March or April, else 0.0. Because execution is at the next session's close, the position effectively covers April and May.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review q4-results-season-india-iqbal-2014 --match yes` (or `--match no --note "..."`)

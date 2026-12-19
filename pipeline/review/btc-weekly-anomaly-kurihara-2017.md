# Bitcoin Weekly Anomaly: Long Monday, Short Tuesday (`btc-weekly-anomaly-kurihara-2017`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The Market Efficiency of Bitcoin: A Weekly Anomaly Perspective (Yutaka Kurihara, Akio Fukushima, 2017). https://econpapers.repec.org/article/sptapfiba/v_3a7_3ay_3a2017_3ai_3a3_3af_3a7_5f3_5f4.htm
- Found by: openalex (`title:the market efficiency of bitcoin a weekly anomaly perspective`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a test for weekly (day-of-week) price anomalies in Bitcoin. A day-of-week long/short rule on BTC-USD can be implemented from daily closes, with the specific day choices assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekday determined from the UTC date of the decision session. Weight map by decision weekday: Sunday=+1, Monday=-1, all other days=0. Fully rebalance every day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-weekly-anomaly-kurihara-2017 --match yes` (or `--match no --note "..."`)

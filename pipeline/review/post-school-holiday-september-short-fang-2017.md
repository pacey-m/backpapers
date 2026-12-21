# Post-School-Holiday September Short on US Equity Index Futures (`post-school-holiday-september-short-fang-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: School Holidays and Stock Market Seasonality (Lily H. Fang, Chunmei Lin, Yuping Shao, 2017). https://doi.org/10.1111/fima.12182
- Found by: openalex (`doi:10.1111/fima.12182`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar effect: returns are lower in the month after major school holidays, with September in the US as the clearest case. A short-September rule on equity index futures can be tested with daily prices. All details are assumed from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only act when the decision date is the last session of August (go short) or any other month-end (go flat). With a monthly schedule, the September position is held until the September month-end rebalance sets all weights to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review post-school-holiday-september-short-fang-2017 --match yes` (or `--match no --note "..."`)

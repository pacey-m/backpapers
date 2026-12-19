# Post-Repurchase Drift After Program Completion (`repurchase-completion-drift-bargeron-2017`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: The Timing and Source of Long-Run Returns Following Repurchases (Leonce L. Bargeron, Alice A. Bonaimé, Shawn Thomas, 2017). https://doi.org/10.1017/s0022109017000084
- Found by: openalex (`doi:10.1017/s0022109017000084`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/3A0AA39EF30BB41483794352CDB40BAC/S0022109017000084a.pdf/div-class-title-the-timing-and-source-of-long-run-returns-following-repurchases-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an event study of returns after open-market repurchase authorizations, completion announcements, subsequent authorizations and takeover bids. Its event dates come from SDC and Factiva news searches, so no free daily price series can supply them. The paper also says it is not meant to be an implementable trading strategy.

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
      `python -m pipeline review repurchase-completion-drift-bargeron-2017 --match yes` (or `--match no --note "..."`)

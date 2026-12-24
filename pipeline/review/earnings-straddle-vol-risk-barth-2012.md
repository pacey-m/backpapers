# Earnings Announcement Straddle Returns and Non-Diversifiable Volatility Risk (`earnings-straddle-vol-risk-barth-2012`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Non-Diversifiable Volatility Risk and Risk Premiums at Earnings Announcements (Mary E. Barth, Eric C. So, 2012). https://doi.org/10.2308/accr-50758
- Found by: openalex (`doi:10.2308/accr-50758`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy is option straddle returns around firms' earnings announcements, sorted by how much non-diversifiable volatility risk each announcement poses. That needs option prices and earnings announcement dates, and neither can be built from free daily closing prices.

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
      `python -m pipeline review earnings-straddle-vol-risk-barth-2012 --match yes` (or `--match no --note "..."`)

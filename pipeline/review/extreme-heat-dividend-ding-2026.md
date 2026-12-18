# Extreme Heat Exposure and Dividend Payout (China A-shares) (`extreme-heat-dividend-ding-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Climate risk and corporate dividend policy: evidence from extreme heat exposure in China (Yue Ding, Ke Feng, 郭麗華, Yuan George Shan, 2026). https://doi.org/10.1108/arj-09-2026-0832
- Found by: openalex (`doi:10.1108/arj-09-2026-0832`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an accounting study of how extreme heat exposure affects Chinese firms' dividend payouts (Logit/Tobit on firm-level data). It describes no trading strategy, and its core signal needs firm and subsidiary locations, climate data and dividend records that free daily price series cannot supply.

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
      `python -m pipeline review extreme-heat-dividend-ding-2026 --match yes` (or `--match no --note "..."`)

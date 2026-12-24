# FX Asymmetric Information Risk (Permanent Price Impact Strategy) (`fx-asymmetric-info-impact-ranaldo-2021`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Asymmetric information risk in FX markets (Angelo Ranaldo, Fabricius Somogyi, 2021). https://doi.org/10.1016/j.jfineco.2020.12.007
- Found by: openalex (`doi:10.1016/j.jfineco.2020.12.007`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X20303470/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a permanent price impact estimated from proprietary, participant-level FX order flow data, which no free daily price series can approximate. Only the abstract was available.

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
      `python -m pipeline review fx-asymmetric-info-impact-ranaldo-2021 --match yes` (or `--match no --note "..."`)

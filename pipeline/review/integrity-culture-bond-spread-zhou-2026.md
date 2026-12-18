# Regional Integrity Culture and Bond Risk Compensation (China) (`integrity-culture-bond-spread-zhou-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Integrity culture and bond risk compensation: evidence from the Chinese secondary bond market (Yucheng Zhou, 吴世农, Jinchang Chen, 2026). https://doi.org/10.1080/21697213.2026.2764499
- Found by: openalex (`doi:10.1080/21697213.2026.2764499`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an empirical study of Chinese corporate bond risk compensation tied to prefecture-level fraud crime rates and issuer data; it needs regional crime statistics and bond-level data that no free daily price series can provide, and it describes no tradable rule.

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
      `python -m pipeline review integrity-culture-bond-spread-zhou-2026 --match yes` (or `--match no --note "..."`)

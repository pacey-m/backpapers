# Global Climate Mimicking Factor in Canadian Equities (`climate-mimicking-canada-ekponon-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Climate Risk Premium in Canada: Evidence from Domestic and Global Climate Exposure (Adelphe Ekponon, Maral Kichian, Aaron Tormeti, 2026). https://doi.org/10.2139/ssrn.7762698
- Found by: ssrn (`doi:10.2139/ssrn.7762698`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper describes a tradable long-short climate-mimicking factor. Its signal is each stock's beta to innovations in global climate indicators and in the Canadian Actuaries Climate Index, and none of these series exists as a free daily price series. The paper also trades the Canadian equity cross-section, which the engine does not offer.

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
      `python -m pipeline review climate-mimicking-canada-ekponon-2026 --match yes` (or `--match no --note "..."`)

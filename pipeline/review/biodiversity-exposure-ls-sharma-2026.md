# Facility-Level Biodiversity Exposure Long-Short (`biodiversity-exposure-ls-sharma-2026`)

- Outcome: **not_replicable** on 2026-12-13 (AI-generated, unverified)
- Paper: Do Corporate Disclosures and Stock Returns Reflect Biodiversity Exposure? Facility-Level Evidence (Rudraksha Dev Sharma, Manisha Yadav, 2026). https://doi.org/10.2139/ssrn.7684881
- Found by: ssrn (`doi:10.2139/ssrn.7684881`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's tradable idea is a cross-sectional sort of US stocks on a facility-level biodiversity exposure score. That score needs facility locations, protected-area maps, threatened-species ranges and facility emissions weights, none of which can be derived from daily prices.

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
      `python -m pipeline review biodiversity-exposure-ls-sharma-2026 --match yes` (or `--match no --note "..."`)

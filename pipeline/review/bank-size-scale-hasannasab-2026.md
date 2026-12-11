# European Bank Size and Scale-Economies Double Sort (`bank-size-scale-hasannasab-2026`)

- Outcome: **not_replicable** on 2026-12-11 (AI-generated, unverified)
- Paper: Are Big Banks Too-Big-To-Fail? An Investigation Into The Size Premium And Scale Economies For European Banks (Maryam Hasannasab, Dimitris Margaritis, Maria Psillaki, 2026). https://doi.org/10.2139/ssrn.7795679
- Found by: ssrn (`doi:10.2139/ssrn.7795679`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's core signal is a double sort of European bank stocks on size (market capitalisation or total assets) and a DEA-based scale-elasticity measure. Both need bank balance-sheet and market-cap data that free daily price series cannot supply. European bank stocks are also outside the engine's universe.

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
      `python -m pipeline review bank-size-scale-hasannasab-2026 --match yes` (or `--match no --note "..."`)

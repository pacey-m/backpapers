# Market Timing with WSJ Narrative Dispersion (`narrative-dispersion-timing-jiang-2026`)

- Outcome: **not_replicable** on 2026-12-11 (AI-generated, unverified)
- Paper: Narrative Dispersion and Stock Returns Predictability (Fuwei Jiang, Can Yang, Ruzheng Tian, 2026). https://doi.org/10.2139/ssrn.7769978
- Found by: ssrn (`doi:10.2139/ssrn.7769978`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper times the US stock market with a monthly signal built from the topic composition of Wall Street Journal articles, the Shannon entropy of topic shares. That text-based signal cannot be computed or approximated from free daily price series.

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
      `python -m pipeline review narrative-dispersion-timing-jiang-2026 --match yes` (or `--match no --note "..."`)

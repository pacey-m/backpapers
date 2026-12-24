# Bitcoin Trading on Social Media Polarization and Exchange Volume Signals (`social-signals-bitcoin-garcia-2015`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Social signals and algorithmic trading of Bitcoin (David García, Frank Schweitzer, 2015). https://doi.org/10.1098/rsos.150288
- Found by: openalex (`doi:10.1098/rsos.150288`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signals are Twitter-derived emotional valence and opinion polarization, plus exchange volume, Google search and Bitcoin network data. None of these is available from free daily price series, and a price-only proxy would not test the paper's idea.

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
      `python -m pipeline review social-signals-bitcoin-garcia-2015 --match yes` (or `--match no --note "..."`)

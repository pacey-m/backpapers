# Trailing Sharpe-Ratio Selection Applied to Sector ETFs (`sharpe-selection-sector-etf-depaula-2022`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Investment fund selection techniques from the perspective of Brazilian pension funds (Jéssica Santos de Paula, Robert Aldo Iquiapaza, 2022). https://doi.org/10.1590/1808-057x202113250
- Found by: openalex (`doi:10.1590/1808-057x202113250`); text used: abstract only (open-access PDF: HTTP 403 for https://www.scielo.br/j/rcf/a/kVcms89qfR57NVyZrQHYTmc/?lang=en&format=pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says choosing funds by trailing Sharpe ratio works best. The Brazilian fund data cannot be had for free, so I test the same selection rule on liquid US sector ETFs, as a long-short version.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple daily returns over the last 252 sessions up to the decision date. Skip the rebalance if fewer than 252 sessions of history are available. Break ties by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sharpe-selection-sector-etf-depaula-2022 --match yes` (or `--match no --note "..."`)

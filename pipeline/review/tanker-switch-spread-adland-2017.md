# Product vs Crude Tanker Equity Spread with Entry-Exit Triggers (`tanker-switch-spread-adland-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Valuing cargo flexibility in oil transportation (Roar Ådland, David Hansson, Levin von der Wense, 2017). https://doi.org/10.1080/03088839.2017.1366079
- Found by: openalex (`doi:10.1080/03088839.2017.1366079`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The paper's tradable idea is an entry-exit rule with triggers on the clean-versus-dirty tanker freight differential. Freight rates are not free daily data, so I test a loose proxy: a mean-reverting pair trade with entry and exit bands on the relative price of product-tanker and crude-tanker equities.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use data up to the decision date only; the first trades happen once 250 sessions of history exist. Track entry date per position for the 120-session time stop. If any ticker lacks a price on the date, stay with the current state.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tanker-switch-spread-adland-2017 --match yes` (or `--match no --note "..."`)

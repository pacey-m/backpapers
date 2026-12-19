# Flat Term Structure of Equity Risk Premia (Dividend Strips) (`dividend-term-structure-flat-schulz-2016`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: On the Timing and Pricing of Dividends: Comment (Florian Schulz, 2016). https://doi.org/10.1257/aer.20131416
- Found by: openalex (`doi:10.1257/aer.20131416`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an empirical comment on the term structure of equity risk premia. It relies on dividend-strip prices from options and futures, and on ex-dividend-day micro data with investor tax treatment. No free daily price series approximates these, and the finding (a flat term structure) is a result, not a trading rule.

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
      `python -m pipeline review dividend-term-structure-flat-schulz-2016 --match yes` (or `--match no --note "..."`)

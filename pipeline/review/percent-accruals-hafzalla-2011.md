# Percent Accruals Hedge Strategy (`percent-accruals-hafzalla-2011`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Percent Accruals (Nader Hafzalla, Russell J. Lundholm, E. Matthew Van Winkle, 2011). https://doi.org/10.2308/accr.00000011
- Found by: openalex (`doi:10.2308/accr.00000011`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal, accruals scaled by earnings, is built from balance-sheet and income-statement data, which free daily price series cannot supply or approximate.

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
      `python -m pipeline review percent-accruals-hafzalla-2011 --match yes` (or `--match no --note "..."`)

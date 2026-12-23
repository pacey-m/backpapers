# Post-Turnover Volatility Increase After CEO/Chair Replacement (Vietnam) (`managerial-turnover-volatility-vo-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Does managerial replacement matter for stock return volatility? (Thi Thuy Anh Vo, 2026). https://doi.org/10.1108/par-02-2025-0030
- Found by: openalex (`doi:10.1108/par-02-2025-0030`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an event study of CEO and Chair turnovers at Vietnamese listed firms. It relies on hand-collected turnover events and reasons for them, and it gives no tradable rule. Free daily price data cannot supply these events or approximate them.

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
      `python -m pipeline review managerial-turnover-volatility-vo-2026 --match yes` (or `--match no --note "..."`)

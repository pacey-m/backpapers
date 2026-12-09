# Revenue per Employee Among US-Staffed Firms (`us-staffed-rev-per-employee-liew-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Productive at Home -- Why Revenue per Employee Predicts Stock Returns Only for US-Staffed Firms (Jim Liew, Katherine Liew, 2026). https://doi.org/10.2139/ssrn.7687925
- Found by: ssrn (`doi:10.2139/ssrn.7687925`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. Both sorting signals, revenue per employee and the US-staffed workforce share from Form 5500 401(k) participant counts, need accounting, headcount and regulatory filing data that no free daily price series provides.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.7, annual return: 0.066, annual vol: None
- Where: Abstract: long-short portfolio (productive US-staffed minus unproductive offshore-staffed), July 2002 to December 2025, 6.6% a year, Sharpe ratio 0.70.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review us-staffed-rev-per-employee-liew-2026 --match yes` (or `--match no --note "..."`)

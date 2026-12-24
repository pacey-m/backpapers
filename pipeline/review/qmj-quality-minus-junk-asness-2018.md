# Quality Minus Junk (QMJ) Factor (`qmj-quality-minus-junk-asness-2018`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Quality minus junk (Clifford S. Asness, Andrea Frazzini, Lasse Heje Pedersen, 2018). https://doi.org/10.1007/s11142-018-9470-2
- Found by: openalex (`doi:10.1007/s11142-018-9470-2`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11142-018-9470-2.pdf), read in memory, cut to the first 200,000 of 207,870 characters
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The quality score is built from accounting data (gross profits, ROE, accruals, leverage, O-score, Z-score, earnings volatility, five-year growth in profitability) that daily prices cannot supply, even approximately. A price-only low-beta proxy would be a different strategy, and the library already has several betting-against-beta entries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.47, annual return: None, annual vol: None
- Where: Table 4 Panel A, US long sample 7/1957-12/2016, QMJ annualised Sharpe 0.47 (global sample 0.64). Excess return 0.29%/month.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review qmj-quality-minus-junk-asness-2018 --match yes` (or `--match no --note "..."`)

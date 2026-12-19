# January Effect in ASEAN Country ETFs (`january-asean-etfs-mubaroq-2025`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Market Anomalies and Investor Behavior: The January Effect in ASEAN Countries (Afiq Chamim Mubaroq, Christina Tri Setyorini, Ascaryan Rafinda, Pangeran Fajar Ramdhani, Osama Alhendi, Muhammad Arif Ikhsanudin, 2025). https://doi.org/10.15408/etk.v24i2.41491
- Found by: openalex (`doi:10.15408/etk.v24i2.41491`); text used: open-access PDF (https://journal.uinjkt.ac.id/index.php/etikonomi/article/download/41491/17765), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper only tests whether January returns differ from other months in ASEAN equity indices, but a January-only long position in ASEAN country ETFs is directly testable with daily prices. The paper itself finds the effect inconsistent, so this is a test of a weak anomaly.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision on the last session of December -> long; any other month-end -> flat. Weights 1/6 each across available ETFs (EPHE and others may have gaps; renormalise to available ones).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-asean-etfs-mubaroq-2025 --match yes` (or `--match no --note "..."`)

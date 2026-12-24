# Healthcare and Biotech ETFs Minus Global Equity Spread (`healthcare-biotech-minus-global-spread-marti-ballester-2020`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Financial Performance of SDG Mutual Funds Focused on Biotechnology and Healthcare Sectors (Carmen‐Pilar Martí‐Ballester, 2020). https://doi.org/10.3390/su12052032
- Found by: openalex (`doi:10.3390/su12052032`); text used: open-access PDF (https://www.mdpi.com/2071-1050/12/5/2032/pdf?version=1583498473), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a fund-performance study with no trading rule, but its finding (healthcare and biotech funds earn higher alpha than conventional global funds) maps onto a dollar-neutral ETF spread. This is a loose, low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant weights XLV 0.25, IBB 0.25, ACWI -0.5 on the last session of each month. No warm-up is needed. Hold from the first decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review healthcare-biotech-minus-global-spread-marti-ballester-2020 --match yes` (or `--match no --note "..."`)

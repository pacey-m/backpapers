# HARA Decomposition: CRRA Stocks on Excess Wealth plus Financing Bond (`hara-floor-decomposition-shen-2025`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Dynamic Portfolio Allocation Under Market Incompleteness and Wealth Effects (Yiwen Shen, Chenxu Li, Olivier Scaillet, Yueting Jiang, 2025). https://doi.org/10.1287/opre.2024.0976
- Found by: openalex (`doi:10.1287/opre.2024.0976`); text used: abstract only (open-access PDF: GET https://access.archive-ouverte.unige.ch/access/metadata/3c91a6c2-ff7b-42c4-92f2-c3e592e8e566/download failed: <urlopen error timed out>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly theory, but the abstract gives an implementable rule: a HARA investor holds a CRRA risky portfolio on wealth above the subsistence level, plus a financing bond portfolio that funds the subsistence level. This is built as a CPPI-style stock/bond allocation from the abstract only, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes within the visible window; the first month-end starts W=1, F=0.6, with initial weights from e=0.4 (stock 0.6, IEF 0.6). Update W each month: W *= 1 + ws*rSPY + wb*rIEF using the previous weights (uncapped, after the gross scaling). Update F *= 1 + rIEF. Clamp W at a small positive value. The scaling step is only applied when gross > 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hara-floor-decomposition-shen-2025 --match yes` (or `--match no --note "..."`)

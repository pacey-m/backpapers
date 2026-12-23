# Moving-Average Timing of Dry Bulk Freight Exposure (`dry-bulk-ma-timing-tsioumas-2025`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Revisiting rationality in ship investment decisions: empirical evidence from the dry bulk market (Vangelis Tsioumas, Katerina Voutsina, Stratos Papadimitriou, 2025). https://doi.org/10.1108/mabr-01-2025-0012
- Found by: openalex (`doi:10.1108/mabr-01-2025-0012`); text used: abstract only (open-access PDF: HTTP 403 for https://www.emerald.com/mabr/article-pdf/doi/10.1108/MABR-01-2025-0012/10174569/mabr-01-2025-0012en.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's secondhand ship prices and charter rates are not on Yahoo, but its moving-average timing idea can be tested on a dry bulk freight-futures ETF (BDRY). Only the abstract was available, so the test is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip decisions until at least 10 month-end closes exist; hold cash until then. Weight is 1.0 or 0.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dry-bulk-ma-timing-tsioumas-2025 --match yes` (or `--match no --note "..."`)

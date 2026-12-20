# December-May vs June-November Seasonal in G7 Country ETFs (`dec-may-seasonal-g7-patel-2011`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Seasonal Stock Return Patterns In The Seven Industrialized Nations (Jayen B. Patel, Dorla A. Evans, 2011). https://doi.org/10.19030/jabr.v19i3.2177
- Found by: openalex (`doi:10.19030/jabr.v19i3.2177`); text used: abstract only (open-access PDF: HTTP 301 for https://clutejournals.com/index.php/JABR/article/download/2177/2154)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Dec-May versus Jun-Nov seasonal pattern in G7 stock markets, which can be traded with country ETFs and month-of-year timing using daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are only changed at month-end; the month of the decision date plus one determines the regime. Since the sign flips only at end of May and end of November, trades happen rarely. Weights sum to abs 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dec-may-seasonal-g7-patel-2011 --match yes` (or `--match no --note "..."`)

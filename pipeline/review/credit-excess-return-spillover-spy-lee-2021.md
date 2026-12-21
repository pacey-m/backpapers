# Credit Excess-Return Momentum Spillover to Equities (CDS momentum proxy) (`credit-excess-return-spillover-spy-lee-2021`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: CDS Momentum: Slow-Moving Credit Ratings and Cross-Market Spillovers (Jongsub Lee, Andy Naranjo, Stace Sirmans, 2021). https://doi.org/10.1093/rapstu/raaa025
- Found by: openalex (`doi:10.1093/rapstu/raaa025`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/raps/article-pdf/11/2/352/38067271/raaa025.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper needs single-name CDS returns, which are not free. A loose proxy is testable: the trailing excess return of high-yield credit over Treasuries stands in for CDS performance and drives a cross-market equity position.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 63 sessions of history for the signal. HYG starts in 2007, so history is fine. Use month-end sessions. Return weights only for SPY; HYG and IEF must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review credit-excess-return-spillover-spy-lee-2021 --match yes` (or `--match no --note "..."`)

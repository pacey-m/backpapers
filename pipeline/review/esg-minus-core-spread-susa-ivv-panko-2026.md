# ESG ETF minus Core S&P 500 ETF Spread (SUSA vs IVV) (`esg-minus-core-spread-susa-ivv-panko-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Downside Protection or Lower Beta? Long-Run Evidence from a US Environmental, Social and Governance Equity ETF (Matúš Panko, Jakub Sopko, 2026). https://doi.org/10.57017/jaes.v21.5(95).07
- Found by: openalex (`doi:10.57017/jaes.v21.5(95).07`); text used: open-access PDF (https://ritha.eu/storage/2455/7_jaes_Panko,-M-&-Sopko,-J.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a descriptive case study, but its object, the SUSA-minus-IVV return spread, can be traded directly as a dollar-neutral ESG-versus-conventional pair using free ETF prices. Only that static pair is testable; the stress-day pattern is measured contemporaneously and cannot be traded as a signal.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Both tickers trade continuously from before 2016. The weights are constant, so only drift correction creates trades at each month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review esg-minus-core-spread-susa-ivv-panko-2026 --match yes` (or `--match no --note "..."`)

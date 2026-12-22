# International Value-minus-Growth ETF Spread (EAFE) (`value-growth-intl-etf-spread-patari-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: A CLOSER LOOK AT VALUE PREMIUM: LITERATURE REVIEW AND SYNTHESIS (Eero J. Pätäri, Timo H. Leivo, 2015). https://doi.org/10.1111/joes.12133
- Found by: openalex (`doi:10.1111/joes.12133`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a literature review, and its abstract gives only the value-minus-growth idea. We test it as a price-only proxy: a long-short spread between developed-market value and growth ETFs, a regional version that no other library entry covers.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant weights +0.5 EFV, -0.5 EFG on every monthly rebalance date, from the first date with data. No signal warm-up needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-growth-intl-etf-spread-patari-2015 --match yes` (or `--match no --note "..."`)

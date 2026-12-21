# Hedged Momentum, Value and Profitability Factor Blend (`momentum-value-quality-hedged-barillas-2018`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Comparing Asset Pricing Models (Francisco Barillas, Jay A. Shanken, 2018). https://doi.org/10.1111/jofi.12607
- Found by: openalex (`doi:10.1111/jofi.12607`); text used: abstract only (open-access PDF: HTTP 403 for http://www.nber.org/papers/w21771.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract alone, the paper's winning pricing models combine market, momentum, value and profitability factors. We test a tradable proxy: a market-hedged long-short blend of momentum, value and quality factor ETFs. The paper's own factors cannot be built from free prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights, reset at each month-end. Start once all four ETFs have enough history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-value-quality-hedged-barillas-2018 --match yes` (or `--match no --note "..."`)

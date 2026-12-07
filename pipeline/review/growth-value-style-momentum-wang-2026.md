# Monthly Growth-Value Style Momentum Rotation (Strong Rule) (`growth-value-style-momentum-wang-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Momentum-Driven Growth–Value Style Rotation Across Multiple Rebalancing Frequencies: Evidence from the U.S. and Chinese Equity Markets (Z.J. Wang, Weiqi Zhang, Eugene Pinsky, 2026). https://doi.org/10.3390/investment1010003
- Found by: openalex (`doi:10.3390/investment1010003`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core rule, holding last month's winning style between a growth ETF and a value ETF, needs only daily closes of two liquid US style ETFs. The Chinese leg has no free Yahoo proxy, so we test the US monthly specification from the abstract and record the gaps.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end prices as the last available close in each calendar month of the history window. The current decision date is the latest month-end. Only two month-end closes per ETF are needed. If either ETF lacks a previous month-end close, return 50/50.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review growth-value-style-momentum-wang-2026 --match yes` (or `--match no --note "..."`)

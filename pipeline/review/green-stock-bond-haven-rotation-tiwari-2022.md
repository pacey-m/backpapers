# Green Stocks to Green Bonds Safe-Haven Rotation (`green-stock-bond-haven-rotation-tiwari-2022`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Tail risk dependence, co-movement and predictability between green bond and green stocks (Aviral Kumar Tiwari, Emmanuel Joel Aikins Abakah, OlaOluwa Simon Yaya, Kingsley Opoku Appiah, 2022). https://doi.org/10.1080/00036846.2022.2085869
- Found by: openalex (`doi:10.1080/00036846.2022.2085869`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives no explicit trading rule, but its finding that green bonds act as a safe haven for green stocks in bearish regimes can be turned into a simple rotation between a clean-energy ETF and a green bond ETF. This is implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than 50 ICLN observations are available, hold no position. Use adjusted closes; weekly decision on the last session of each week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review green-stock-bond-haven-rotation-tiwari-2022 --match yes` (or `--match no --note "..."`)

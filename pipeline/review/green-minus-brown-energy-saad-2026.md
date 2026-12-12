# Green-minus-Brown U.S. Energy Long-Short (Clean Energy vs Fossil ETFs) (`green-minus-brown-energy-saad-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: Green alpha or brown risk? Environmental pillar scores and multifactor asset pricing evidence from U.S. energy portfolios (Sanyah Saad, Musa Khan, 2026). https://doi.org/10.1016/j.gecadv.2026.100049
- Found by: openalex (`doi:10.1016/j.gecadv.2026.100049`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2950138526000203/pdf)
- Model: claude-opus-5-5
- Decision: replicate. The paper's EPS sort needs Refinitiv ESG scores, which no free source provides, but its first split (green alternative-energy firms versus fossil-fuel firms by business activity) can be tested with liquid clean-energy and oil-and-gas ETFs as a monthly long-short. Only the abstract is available, so this is a low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static target weights returned at every month-end: ICLN, PBW and QCLN at +1/3 each; XLE and XOP at -0.5 each. All tickers have traded since before 2016, so no warm-up is needed. Return the targets from the first decision date onward. If a ticker has a missing price on a decision date, return the targets unchanged; the engine handles execution.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review green-minus-brown-energy-saad-2026 --match yes` (or `--match no --note "..."`)

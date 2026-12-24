# Growth Minus Value Spread (War Vulnerability of High Book-to-Market) (`growth-minus-value-war-abbassi-2022`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: What makes firms vulnerable to the Russia–Ukraine crisis? (Wajih Abbassi, Vineeta Kumari, Dharen Kumar Pandey, 2022). https://doi.org/10.1108/jrf-05-2022-0108
- Found by: openalex (`doi:10.1108/jrf-05-2022-0108#growth-minus-value-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Growth minus value spread: Monthly, long growth ETF (IVW) and short value ETF (IVE) with equal 0.5 weights, reflecting the paper's finding that high book-to-market firms are more exposed to exogenous shocks.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's finding that high book-to-market firms are more exposed to the shock can be turned into a monthly long growth (IVW) and short value (IVE) spread using free ETF prices. It is distinct from the main size-spread entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant weights IVW=+0.5, IVE=-0.5 on every month-end decision date. No warm-up needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review growth-minus-value-war-abbassi-2022 --match yes` (or `--match no --note "..."`)

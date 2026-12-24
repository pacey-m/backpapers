# International January Small-Minus-Large Spread (SCZ vs EFA) (`january-intl-small-minus-large-kim-2010`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Information Uncertainty Risk and Seasonality in International Stock Markets (Dongcheol Kim, 2010). https://doi.org/10.1111/j.2041-6156.2010.00011.x
- Found by: openalex (`doi:10.1111/j.2041-6156.2010.00011.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's core observable is the January size spread (smallest minus largest portfolios) in developed markets. It can be tested with international small-cap and large-cap ETFs as a January-only long-short rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SCZ has traded since Dec 2007, so history is sufficient. Only the December month-end and January month-end decisions matter: on a December month-end decision return {SCZ: 0.5, EFA: -0.5}; on a January month-end return zeros; all other months zeros (or hold zero). Determine the month from the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-intl-small-minus-large-kim-2010 --match yes` (or `--match no --note "..."`)

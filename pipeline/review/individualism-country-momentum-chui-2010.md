# Country Momentum in High-Individualism Markets (`individualism-country-momentum-chui-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Individualism and Momentum around the World (Andy C.W. Chui, Sheridan D. Titman, K.C. John Wei, 2010). https://doi.org/10.1111/j.1540-6261.2009.01532.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2009.01532.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says momentum profits are larger in high-individualism countries, so I test cross-sectional momentum on country ETFs restricted to high-Hofstede-individualism markets, using standard 12-1 month momentum.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes; if fewer than 253 sessions of history are available, hold no positions. Ties are broken by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review individualism-country-momentum-chui-2010 --match yes` (or `--match no --note "..."`)

# G10 Currency Carry High-Minus-Low (Lustig-Verdelhan Portfolios) (`fx-carry-hml-g10-burnside-2011`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: The Cross Section of Foreign Currency Risk Premia and Consumption Growth Risk: Comment (Craig Burnside, 2011). https://doi.org/10.1257/aer.101.7.3456
- Found by: openalex (`doi:10.1257/aer.101.7.3456`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It is a comment on the Lustig-Verdelhan carry portfolios (borrow USD, lend high-interest currencies), which can be tested with G10 currency pairs and their interest-rate differentials.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the interest-rate difference supplied by the engine for each pair on the decision date. For USD_X pairs, negate it to get the currency's rate minus the USD rate. Ties are broken alphabetically. Weights on the pair are positive for a long currency X_USD, negative for a long currency USD_X, and the reverse for short currencies.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-carry-hml-g10-burnside-2011 --match yes` (or `--match no --note "..."`)

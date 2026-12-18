# Monetary Policy Direction and Equity Duration Spread (`policy-duration-spread-sena-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Monetary Policy and the Term Structure of Equity Risk Premia (Marcelo Jardim Sena, Ruy Ribeiro, Leandro Gomes, 2026). https://doi.org/10.2139/ssrn.7797040
- Found by: ssrn (`doi:10.2139/ssrn.7797040`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It implies that tightening hits long-horizon dividend claims (long-duration equity) hardest, so I turned it into a market-neutral spread between growth and value ETFs, signed by the direction of the short-term rate.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
^IRX is a yield in percent; compute the difference of levels, not a return. If ^IRX has NaN on the decision date, forward-fill. No position (all zeros) when |d| <= 0.10. ^IRX weight must always be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review policy-duration-spread-sena-2026 --match yes` (or `--match no --note "..."`)

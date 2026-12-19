# Monetary Policy Shock Tilt on Value and Small-Cap Spreads (`monetary-shock-style-spread-kontonikas-2013`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: On Monetary Policy and Stock Market Anomalies (Alexandros Kontonikas, Alexandros Kostakis, 2013). https://doi.org/10.1111/jbfa.12028
- Found by: openalex (`doi:10.1111/jbfa.12028`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract only gives an empirical finding: value, small and loser stocks react more strongly to monetary policy shocks than growth, big and winner stocks. We turn that into a tradable long-short spread rule driven by a short-rate change proxy, implemented from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
^IRX is signal-only (weight 0). Use dropna on ^IRX and compute d from the last available value at each month-end versus 63 sessions earlier. If history is insufficient, hold zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monetary-shock-style-spread-kontonikas-2013 --match yes` (or `--match no --note "..."`)

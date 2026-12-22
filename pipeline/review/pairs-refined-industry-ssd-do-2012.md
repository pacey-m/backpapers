# Distance Pairs Trading Within Correlation-Matched Peer Groups (Cost-Aware) (`pairs-refined-industry-ssd-do-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: ARE PAIRS TRADING PROFITS ROBUST TO TRADING COSTS? (Binh Do, Robert W. Faff, 2012). https://doi.org/10.1111/j.1475-6803.2012.01317.x
- Found by: openalex (`doi:10.1111/j.1475-6803.2012.01317.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a distance-based pairs trading rule on US stocks that can be implemented from daily closes of point-in-time S&P 500 members. Industry groups are approximated with return-correlation matching.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep pair state (pairs, formation start prices, sd, open direction) between calls, re-forming when 126 sessions have passed since the last formation. On the first decision date, form pairs immediately. Compute SSD vectorised via the identity ||a||^2 + ||b||^2 - 2a.b on the normalized matrix. Only the entry and exit logic needs 'no change' handling. Weights are recomputed daily from open pair states. Use only the stocks with complete data in the 252-session window. Gross exposure must stay at or below 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pairs-refined-industry-ssd-do-2012 --match yes` (or `--match no --note "..."`)

# High-Frequency Distance Pairs Trading (intraday, US large caps) (`hf-pairs-intraday-bowen-2010`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: High-Frequency Equity Pairs Trading: Transaction Costs, Speed of Execution, and Patterns in Returns (David A. Bowen, Mark C. Hutchinson, Niall O’Sullivan, 2010). https://doi.org/10.3905/jot.2010.5.3.031
- Found by: openalex (`doi:10.3905/jot.2010.5.3.031`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes intraday distance-method pairs trading, which can be approximated on US large caps with the intraday engine. FTSE100 data is unavailable, so a fixed list of liquid US stocks stands in for it.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the formation window each day from the previous 20 sessions of 30-minute closes. Std is of the spread over the formation window. Keep entry-state per pair so that the zero-cross exit works. Force a flat portfolio at close-1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hf-pairs-intraday-bowen-2010 --match yes` (or `--match no --note "..."`)

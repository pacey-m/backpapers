# Distance-Method Pairs Trading (S&P 500 Implementation of UK Pairs Study) (`distance-pairs-sp500-bowen-2014`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Pairs trading in the UK equity market: risk and return (David A. Bowen, Mark C. Hutchinson, 2014). https://doi.org/10.1080/1351847x.2014.953698
- Found by: openalex (`doi:10.1080/1351847x.2014.953698`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Pairs trading (Gatev-style distance method) can be implemented from daily closes; the paper's UK stock universe is replaced by the point-in-time S&P 500 since only the abstract is available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Greedy pair selection: compute pairwise distances via matrix operations on normalised prices (about 500 columns is fine). Drop a pair if one stock disappears from the data; close it. Track entry state per pair between calls using the positions' entry info; return no change on days with no signal. Scale weights so gross never exceeds 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review distance-pairs-sp500-bowen-2014 --match yes` (or `--match no --note "..."`)

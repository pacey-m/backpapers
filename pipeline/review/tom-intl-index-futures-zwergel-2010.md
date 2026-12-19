# Turn-of-the-Month Trading Rule on Equity Index Futures (`tom-intl-index-futures-zwergel-2010`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: On the exploitability of the turn-of-the-month effect–an international perspective (Bernhard Zwergel, 2010). https://doi.org/10.1080/09603101003724307
- Found by: openalex (`doi:10.1080/09603101003724307`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a clear turn-of-the-month rule on stock-index futures, which can be tested with the engine's CME equity-index futures. The paper's non-US futures are not on the engine's list.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Count sessions from the NYSE calendar available in the data. Entry decision at the close of the third-to-last session of the month (fills at the close of the second-to-last). Exit decision at the close of the 3rd session of the new month (fills at the 4th session's close). If the month has fewer sessions than needed, handle gracefully. Return no change on days between entry and exit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-intl-index-futures-zwergel-2010 --match yes` (or `--match no --note "..."`)

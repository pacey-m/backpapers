# Bitcoin Spot Trend-Chasing Moving-Average Rules (`btc-ma-trend-rules-shynkevich-2020`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Impact of bitcoin futures on the informational efficiency of bitcoin spot market (Andrei Shynkevich, 2020). https://doi.org/10.1002/fut.22164
- Found by: openalex (`doi:10.1002/fut.22164`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes mechanical trend-chasing (price continuation) rules on bitcoin spot, which can be implemented with daily BTC-USD closes; details are filled with the standard moving-average choice.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Before 50 days of history, hold no position. Decide at each daily close; the engine fills at the next session close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-ma-trend-rules-shynkevich-2020 --match yes` (or `--match no --note "..."`)

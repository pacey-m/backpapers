# CHF-Funded G10 Carry with a Volatility Filter (`chf-funded-carry-volfilter-hoffmann-2012`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Determinants of carry trades in Central and Eastern Europe (A. Hoffmann, 2012). https://doi.org/10.1080/09603107.2012.663470
- Found by: openalex (`doi:10.1080/09603107.2012.663470`); text used: open-access PDF (https://www.econstor.eu/bitstream/10419/55536/1/686074386.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's tradable idea is a funding-currency carry trade into high-yield currencies that stops working when volatility rises. CEE currencies are not available, so it is tested on G10 currencies funded in CHF with a realised-volatility filter, which is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
CHF_NOK, CHF_SEK and CHF_JPY have CHF as base: use a negative weight for a long foreign-currency position, and flip the sign of the interest-rate difference and returns to get the foreign-vs-CHF view. The volatility percentile uses all available history in the window, requiring at least 250 weekdays; otherwise do not filter.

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
      `python -m pipeline review chf-funded-carry-volfilter-hoffmann-2012 --match yes` (or `--match no --note "..."`)

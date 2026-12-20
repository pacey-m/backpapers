# Same Half-Hour Continuation Across Sector ETFs (`intraday-halfhour-continuation-heston-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Intraday Patterns in the Cross‐section of Stock Returns (Steven L. Heston, Robert A. Korajczyk, Ronnie Sadka, 2010). https://doi.org/10.1111/j.1540-6261.2010.01573.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2010.01573.x`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1540-6261.2010.01573.x)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a testable rule: a stock's return in a given half-hour tends to repeat the returns of the same half-hour on previous days. The engine's intraday mode can test this on liquid ETFs. I wrote it from the abstract only, as a long-short sector-ETF version.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 30-minute bars. Bar return 10:00-10:30 means close of the 10:30-labelled bar over close of the 10:00-labelled bar, so check the bar label convention. At 10:00 compute signals only from prior days. At 10:30 flatten. Use no overnight positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intraday-halfhour-continuation-heston-2010 --match yes` (or `--match no --note "..."`)

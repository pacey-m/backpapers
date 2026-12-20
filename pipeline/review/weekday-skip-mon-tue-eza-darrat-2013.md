# Skip Monday and Tuesday: South Africa Day-of-Week Effect (`weekday-skip-mon-tue-eza-darrat-2013`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Seasonal Anomalies: A Closer Look at the Johannesburg Stock Exchange (Ali F. Darrat, 2013). https://doi.org/10.7903/cmr.10629
- Found by: openalex (`doi:10.7903/cmr.10629`); text used: abstract only (open-access PDF: HTTP 404 for https://cmr-journal.org/article/download/10629/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a day-of-the-week effect (weak Monday and Tuesday returns versus Wednesday) on the Johannesburg market. It can be tested out of sample on a South Africa ETF with daily closes by holding only Wednesday to Friday returns.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 1.0 if the decision date's weekday is Mon, Tue or Wed, else 0. Warm-up needs no lookback. Daily rebalance with the target recomputed each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekday-skip-mon-tue-eza-darrat-2013 --match yes` (or `--match no --note "..."`)

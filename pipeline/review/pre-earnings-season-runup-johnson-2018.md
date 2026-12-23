# Pre-Earnings-Season Run-Up Calendar Proxy (`pre-earnings-season-runup-johnson-2018`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Asymmetric Trading Costs Prior to Earnings Announcements: Implications for Price Discovery and Returns (Travis L. Johnson, Eric C. So, 2018). https://doi.org/10.1111/1475-679x.12189
- Found by: openalex (`doi:10.1111/1475-679x.12189`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/1475-679X.12189)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The firm-level earnings-date signal is not available from prices, but the abstract's predictable run-up before announcements, followed by a reversal, can be tested through a calendar proxy: long the S&P 500 future in the pre-announcement and early earnings-season window each quarter. This is a loose proxy and is rated low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Window uses NYSE session counts: count sessions within the calendar month (Jan/Apr/Jul/Oct). Weight 1 if the decision date is the last session of Mar/Jun/Sep/Dec or sessions 1-14 of Jan/Apr/Jul/Oct (execution at the next close then covers sessions through the 15th). Otherwise 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pre-earnings-season-runup-johnson-2018 --match yes` (or `--match no --note "..."`)

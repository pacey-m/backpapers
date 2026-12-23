# SIP-Date Effect on Indian Equities (INDA) (`sip-dates-india-etf-lalwani-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Scheduled Retail Flows and Index Returns: The SIP-Date Effect on the NIFTY 50, 2016–2026 (Abhishek Lalwani, 2026). https://doi.org/10.5281/zenodo.25542725
- Found by: openalex (`doi:10.5281/zenodo.25542725`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a clear calendar rule (long on the first session on or after the 1st, 5th, 10th and 15th of each month). It can be tested with a US-listed India ETF, and I filled in the details the abstract leaves open.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The function sees only past data, so compute target sessions from a NYSE calendar. Use pandas business days minus the standard NYSE holidays, extended about 3 sessions beyond the decision date. Alternatively, approximate: for each month and day in {1,5,10,15}, T is the first business day on or after that date, skipping known NYSE holidays. Then weight = 1 if the session two ahead of the decision date is in the T set. Weights are 0 elsewhere.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sip-dates-india-etf-lalwani-2026 --match yes` (or `--match no --note "..."`)

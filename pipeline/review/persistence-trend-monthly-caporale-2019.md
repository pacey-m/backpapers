# Monthly Trend Following on Persistent Markets (Long Memory by Frequency) (`persistence-trend-monthly-caporale-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Long memory and data frequency in financial markets (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, 2019). https://doi.org/10.1080/00949655.2019.1599377
- Found by: openalex (`doi:10.1080/00949655.2019.1599377`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/00949655.2019.1599377?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says persistence is stronger at low frequencies and that trend-based trading can profit, so I implemented a monthly trend-following rule on equity index and commodity futures. The abstract gives no rule details, so the specific rule is my assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip markets with fewer than 253 sessions of history at the decision date and renormalise by the number of valid signals. Use returns only (back-adjusted prices).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review persistence-trend-monthly-caporale-2019 --match yes` (or `--match no --note "..."`)

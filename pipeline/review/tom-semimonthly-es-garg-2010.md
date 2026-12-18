# Turn-of-the-Month Effect on S&P 500 Futures (Garg et al. seasonal anomalies) (`tom-semimonthly-es-garg-2010`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Seasonal Anomalies in Stock Returns: A Study of Developed and Emerging Markets (Ashish Kumar Garg, Bhag Singh Bodla, Sangeeta Chhabra, 2010). https://doi.org/10.1177/ims.2010.1.2.165
- Found by: openalex (`doi:10.1177/ims.2010.1.2.165`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes calendar effects (turn-of-month, semi-monthly) that can be traded with daily index prices. The details are not in the abstract, so I used standard choices and set confidence to low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the NYSE session list to find each month's last and second-to-last sessions. The decision on the second-to-last session sets weight 1; keep weight 1 through the 2nd session of the next month; the day after the 2nd session the target is 0 (decision made on the 2nd session fills at the 3rd session's close). Concretely: target is 1 on decision dates from the second-to-last session of month m through the 1st session of month m+1, and 0 otherwise. The daily decision on the 2nd session gives 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tom-semimonthly-es-garg-2010 --match yes` (or `--match no --note "..."`)

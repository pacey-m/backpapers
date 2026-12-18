# Moving-Average Market Timing on Individual Stocks (`ma-timing-stocks-glabadanidis-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Market Timing With Moving Averages (Paskalis Glabadanidis, 2015). https://doi.org/10.1111/irfi.12052
- Found by: openalex (`doi:10.1111/irfi.12052`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a 12-month moving-average timing rule (hold the asset when above its MA, otherwise hold cash), applied to portfolios and to individual US stocks, which can be tested on S&P 500 members using daily prices. Details are filled in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by resampling daily closes to the last session of each month; use the last 12 month-ends including the current one. Weight uses N = number of columns present on the decision date; drop stocks with NaN in the window (they get 0 weight but still count in N).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-timing-stocks-glabadanidis-2015 --match yes` (or `--match no --note "..."`)

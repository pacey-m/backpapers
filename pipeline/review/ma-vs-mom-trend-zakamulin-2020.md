# 10-Month Moving-Average Trend Rule on US Equities (`ma-vs-mom-trend-zakamulin-2020`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Trend following with momentum versus moving averages: a tale of differences (Valeriy Zakamulin, Javier Giner, 2020). https://doi.org/10.1080/14697688.2020.1716057
- Found by: openalex (`doi:10.1080/14697688.2020.1716057`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/14697688.2020.1716057?needAccess=true)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It compares momentum and moving-average trend rules, so I implemented the standard 10-month moving-average timing rule on US equities with documented assumptions, and listed other markets as separate entries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end close = last available session close of each calendar month. Need at least 10 month-ends before issuing a signal; hold cash until then. The current (decision) month-end close counts as the latest of the 10 observations.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-vs-mom-trend-zakamulin-2020 --match yes` (or `--match no --note "..."`)

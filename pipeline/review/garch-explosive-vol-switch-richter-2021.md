# Explosive Volatility Regime Switch (GARCH change-epoch proxy) (`garch-explosive-vol-switch-richter-2021`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Testing for parameter change epochs in GARCH time series (Stefan Richter, Weining Wang, Wei Biao Wu, 2021). https://doi.org/10.1093/ectj/utad006
- Found by: openalex (`doi:10.1093/ectj/utad006`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/ectj/advance-article-pdf/doi/10.1093/ectj/utad006/49529042/utad006.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes detecting abnormal periods when GARCH volatility turns integrated or explosive, which I approximate with a price-only volatility-explosion detector used as a risk-off switch on SPY.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the previous state across days (the function is stateless, so recompute the hysteresis by looping over the available history from the first valid date). Hold SPY by default until 271 sessions of history exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review garch-explosive-vol-switch-richter-2021 --match yes` (or `--match no --note "..."`)

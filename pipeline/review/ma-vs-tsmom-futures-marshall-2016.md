# Moving-Average Rule (vs TSMOM) on Diversified Futures (`ma-vs-tsmom-futures-marshall-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Time series momentum and moving average trading rules (Ben R. Marshall, Nhut H. Nguyen, Nuttawat Visaltanachoti, 2016). https://doi.org/10.1080/14697688.2016.1205209
- Found by: openalex (`doi:10.1080/14697688.2016.1205209`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a moving-average (MA) trading rule compared with time-series momentum (TSMOM). Both are computable from daily prices, so I implemented the MA rule long/short on diversified futures, since the paper finds both rules work best outside large-cap stock series.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only month-end closes from the history window; require at least 12 month-ends per market. Weights use N, the count of valid markets at that date. Use ratios only (close / MA), not price levels, because the series are back-adjusted.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-vs-tsmom-futures-marshall-2016 --match yes` (or `--match no --note "..."`)

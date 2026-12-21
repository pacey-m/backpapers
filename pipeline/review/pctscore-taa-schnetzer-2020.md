# Percentile-Score Tactical Allocation (Trend, Risk, Valuation Proxy) (`pctscore-taa-schnetzer-2020`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: How Good Is Tactical Asset Allocation Using Standard Indicators? (Michael Schnetzer, 2020). https://doi.org/10.3905/jpm.2020.1.145
- Found by: openalex (`doi:10.3905/jpm.2020.1.145`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a percentile-score tactical allocation across stocks and bonds in several regions. The trend, risk and a price-based valuation proxy can be built from ETF prices, so I implemented a long-short version from the abstract only. The macro indicators cannot be replicated.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Percentile rank = fraction of historical indicator values <= latest value. Compute indicator series with rolling windows over the supplied history. Skip an asset's indicators that lack enough data; if fewer than 2 assets in a group have scores, hold no position in that group.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pctscore-taa-schnetzer-2020 --match yes` (or `--match no --note "..."`)

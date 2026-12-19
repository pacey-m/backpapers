# Sector Trend Long-Short Rotation (Spillover Proxy) (`sector-trend-spillover-ls-balli-2011`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Time‐Varying Spillover Effects on Sectoral Equity Returns (Hatice Ozer Balli, Faruk Balli, Rosmy Jean Louis, 2011). https://doi.org/10.1111/j.1468-2443.2011.01143.x
- Found by: openalex (`doi:10.1111/j.1468-2443.2011.01143.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available and it describes spillover and trend econometrics, not a trading rule. The closest testable idea is trend-based sector rotation, built as a long-short portfolio of US sector ETFs. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes. If fewer than 127 sessions of history exist, hold cash. Ties are broken by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sector-trend-spillover-ls-balli-2011 --match yes` (or `--match no --note "..."`)

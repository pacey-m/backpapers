# REIT Long-Short on Local Real Estate Market Beta (`local-beta-reit-ls-zhu-2022`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Local Beta: Has Local Real Estate Market Risk Been Priced in REIT Returns? (Bing Zhu, Colin M. Lizieri, 2022). https://doi.org/10.1007/s11146-022-09890-4
- Found by: openalex (`doi:10.1007/s11146-022-09890-4`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11146-022-09890-4.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is each REIT's 'local beta', built from property-level location data (SNL) and metro-area NCREIF direct real estate returns. Neither is available as free daily prices, and no ETF or price series approximates the cross-section of REITs' geographic exposure.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports a non-market alpha of about 4.9% a year (0.41% a month) for the long-short portfolio, in Table 8 Panel B. This is a factor-model alpha, not a return or Sharpe ratio, so it is left unfilled.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review local-beta-reit-ls-zhu-2022 --match yes` (or `--match no --note "..."`)

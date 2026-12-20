# Prospect Theory Value Long-Short on S&P 500 Stocks (`tk-value-anomaly-ls-barberis-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Prospect Theory and Stock Market Anomalies (Nicholas Barberis, Lawrence J. Jin, BAOLIAN WANG, 2021). https://doi.org/10.1111/jofi.13061
- Found by: openalex (`doi:10.1111/jofi.13061`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.13061)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says the paper prices stocks by prospect-theory value computed from each stock's past return distribution. That is an implementable cross-sectional signal on S&P 500 members using prices alone, with the unstated details filled in as standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use vectorised numpy for the TK computation. Ties are rare. Skip stocks lacking enough history. If fewer than 50 stocks qualify, hold the previous weights. For the decile size use floor(N/10), with a minimum of 5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tk-value-anomaly-ls-barberis-2021 --match yes` (or `--match no --note "..."`)

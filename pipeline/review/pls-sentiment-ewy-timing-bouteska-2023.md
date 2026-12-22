# PLS Price-Based Sentiment Index Timing of Korea (EWY) (`pls-sentiment-ewy-timing-bouteska-2023`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Does investor sentiment create value for asset pricing? An empirical investigation of the KOSPI ‐listed firms (Ahmed Bouteska, Taimur Sharif, Mohammad Zoynul Abedin, 2023). https://doi.org/10.1002/ijfe.2836
- Found by: openalex (`doi:10.1002/ijfe.2836`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/ijfe.2836)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes a PLS-aligned investor sentiment index that predicts the aggregate KOSPI return. The original proxies (trading data) are unavailable, so I rebuild the index from daily price-based proxies and trade EWY on its forecast.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Sample dates are every 5th session counting back from the last session (index n-1, n-6, ...). Labelled samples need s+5 <= n-1. The current date's proxies need 252 sessions of history. Use sample std (ddof=0) consistently. If the std of a proxy or of S is zero, hold no position. ^VIX is signal-only with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pls-sentiment-ewy-timing-bouteska-2023 --match yes` (or `--match no --note "..."`)

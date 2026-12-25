# Sentiment-Conditioned Interest-Rate News Timing on SPY (`sentiment-rate-news-interaction-frydman-2020`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: How Market Sentiment Drives Forecasts of Stock Returns (Roman Frydman, Nicholas Mangee, Josh R. Stillwagon, 2020). https://doi.org/10.1080/15427560.2020.1774769
- Found by: openalex (`doi:10.1080/15427560.2020.1774769`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes a sentiment-by-interest-rate-news interaction that can be approximated with VIX and the 10-year yield, so I implemented a low-confidence long/short SPY rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes of ^VIX and ^TNX from the history window. If fewer than 7 month-ends are available, hold cash. Never put weight on ^VIX or ^TNX.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sentiment-rate-news-interaction-frydman-2020 --match yes` (or `--match no --note "..."`)

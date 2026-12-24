# Contrarian Fear-Gauge Sentiment Timing on the S&P 500 (`vix-sentiment-contrarian-spy-aggarwal-2019`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Defining and measuring market sentiments: a review of the literature (Divya Aggarwal, 2019). https://doi.org/10.1108/qrfm-03-2018-0033
- Found by: openalex (`doi:10.1108/qrfm-03-2018-0033`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a review with no specific rule, but its practical implication (a sentiment proxy can drive profitable trading) allows a standard contrarian VIX-sentiment rule to be implemented from daily prices, with low confidence.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track entry date from position info. If VIX history is shorter than 500 sessions use what is available (min 250). Percentile rank = fraction of window values <= today's value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-sentiment-contrarian-spy-aggarwal-2019 --match yes` (or `--match no --note "..."`)

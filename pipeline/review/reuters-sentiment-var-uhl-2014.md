# Reuters News Sentiment Forecasts for Monthly Dow Jones Timing (`reuters-sentiment-var-uhl-2014`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Reuters Sentiment and Stock Returns (Matthias Uhl, 2014). https://doi.org/10.1080/15427560.2014.967852
- Found by: openalex (`doi:10.1080/15427560.2014.967852`); text used: full text (https://www.research-collection.ethz.ch/bitstreams/a8ac8a5f-2b4d-4b91-87dc-e02ee81bb5c3/download), read in memory, references and proofs removed (4,470 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy goes long or short the Dow from forecasts that rest on Thomson Reuters' proprietary news-sentiment scores, which our data does not hold. The headline version also needs index volume and the Conference Board Leading Economic Index.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.62, annual return: 0.22, annual vol: None
- Where: Section 4 text (results summarised in Table 6) of the 2011 working paper: the VECM with negative Reuters sentiment, volume and the Conference Board index, out of sample over the 12 months of 2010 only. The return is stated as 'over 22%', before costs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review reuters-sentiment-var-uhl-2014 --match yes` (or `--match no --note "..."`)

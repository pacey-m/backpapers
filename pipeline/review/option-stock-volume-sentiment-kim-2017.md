# Option-to-Stock Volume Ratio Conditioned on Investor Sentiment (`option-stock-volume-sentiment-kim-2017`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Investor Sentiment and Return Predictability of the Option to Stock Volume Ratio (Jun Sik Kim, Da‐Hea Kim, Sung Won Seo, 2017). https://doi.org/10.1111/fima.12155
- Found by: openalex (`doi:10.1111/fima.12155`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is each stock's option volume relative to its share volume, which needs options data that the engine does not have. Prices alone give no reasonable proxy for it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review option-stock-volume-sentiment-kim-2017 --match yes` (or `--match no --note "..."`)

# Expert Twitter Sentiment Cross-Sectional and Time-Series Momentum on Equity Index Futures (`twitter-sentiment-momentum-grossklussmann-2019`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Buzzwords build momentum: Global financial Twitter sentiment and the aggregate stock market (Axel Groß-Klußmann, Stephan König, Markus Ebner, 2019). https://doi.org/10.1016/j.eswa.2019.06.027
- Found by: openalex (`doi:10.1016/j.eswa.2019.06.027`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0957417419304270/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is directional sentiment extracted from nine years of finance-related Twitter text by expert users. No free daily price series can supply or approximate that, and the paper's price-based momentum benchmark is not the strategy it describes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review twitter-sentiment-momentum-grossklussmann-2019 --match yes` (or `--match no --note "..."`)

# Market Response to Survey-Based Investor Sentiment Publication (`survey-sentiment-response-hengelbrock-2013`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Market Response to Investor Sentiment (Jördis Hengelbrock, Erik Theissen, Christian Westheide, 2013). https://doi.org/10.1111/jbfa.12039
- Found by: openalex (`doi:10.1111/jbfa.12039`); text used: open-access PDF (https://publikationen.ub.uni-frankfurt.de/files/35666/SSRN-id1343798.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a weekly survey-based sentiment index (Sentix for Germany, AAII for the US), which is not available as a free Yahoo price series. No price-only proxy reproduces the paper's announcement-day test.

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
      `python -m pipeline review survey-sentiment-response-hengelbrock-2013 --match yes` (or `--match no --note "..."`)

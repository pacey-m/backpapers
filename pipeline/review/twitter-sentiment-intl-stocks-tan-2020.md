# Firm-Level Twitter Sentiment and Next-Day Returns in International Stocks (`twitter-sentiment-intl-stocks-tan-2020`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Social Media Sentiment in International Stock Returns and Trading Activity (Selin Düz Tan, Oktay Taş, 2020). https://doi.org/10.1080/15427560.2020.1772261
- Found by: openalex (`doi:10.1080/15427560.2020.1772261`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is firm-specific Twitter sentiment and activity (text data), which no free daily price series can approximate. Only the abstract was available, and it gives no price-based rule.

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
      `python -m pipeline review twitter-sentiment-intl-stocks-tan-2020 --match yes` (or `--match no --note "..."`)

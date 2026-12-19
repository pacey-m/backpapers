# AI Narrative Sentiment Predicting Next-Day Bitcoin Returns (`ai-sentiment-btc-nextday-muller-2026`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Investment Narratives and Cross-Market Risk Transmission: Evidence from the AI Sentiment Channel in Bitcoin and Technology Equities (Boaz Muller, Derya Güler, 2026). https://doi.org/10.1080/15427560.2026.2767302
- Found by: openalex (`doi:10.1080/15427560.2026.2767302`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is an AI-derived sentiment index built from Reddit posts and news headlines, which no free daily price series can supply or approximate. The abstract also gives no explicit trading rule, only a next-day Bitcoin return predictability result.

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
      `python -m pipeline review ai-sentiment-btc-nextday-muller-2026 --match yes` (or `--match no --note "..."`)

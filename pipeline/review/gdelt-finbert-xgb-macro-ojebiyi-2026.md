# News-Sentiment XGBoost Direction Trading on EUR/USD, USD/JPY and Treasury Futures (Pre-Registered Replication) (`gdelt-finbert-xgb-macro-ojebiyi-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: News Timing Cannot Explain It: A Pre-Registered Replication of Zhang (2025), "Interpretable Machine Learning for Macro Alpha" (Timothy Ojebiyi, 2026). https://doi.org/10.2139/ssrn.7683159
- Found by: ssrn (`doi:10.2139/ssrn.7683159`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper re-tests a trading strategy, but its core signal is FinBERT sentiment scores of GDELT news headlines fed to an XGBoost classifier. That needs news text and a pretrained language model, which no free daily price series can supply, even approximately.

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
      `python -m pipeline review gdelt-finbert-xgb-macro-ojebiyi-2026 --match yes` (or `--match no --note "..."`)

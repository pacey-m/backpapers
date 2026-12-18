# News Sentiment and Financial Indicator Direction Forecast (CRISP-DM) (`news-sentiment-gbm-direction-tyagi-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Integrating Financial Metrics and News Sentiment for Stock Price Forecasting: A CRISP-DM Framework (Abhi Tyagi, 2026). https://doi.org/10.2139/ssrn.7777921
- Found by: ssrn (`doi:10.2139/ssrn.7777921`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy is a Gradient Boosting/LSTM/CNN direction forecast that depends on VADER and TextBlob sentiment scores computed from news headlines, and no free daily price series carries that text. A price-only version would drop the paper's core idea, and the abstract gives no rules for turning forecasts into trades.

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
      `python -m pipeline review news-sentiment-gbm-direction-tyagi-2026 --match yes` (or `--match no --note "..."`)

# CNN with Attention on Candlestick Charts for S&P 500 Daily Timing (`cnn-attention-chart-timing-chu-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Stock Market Prediction based on CNN with Attention Mechanism (Sylvia Chu, Weige Huang, 2026). https://doi.org/10.2139/ssrn.7758498
- Found by: ssrn (`doi:10.2139/ssrn.7758498`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper does test a timing strategy, going long the S&P 500 when a CNN with spatial attention predicts an up day from 30-day candlestick chart images. That signal needs a deep convolutional network trained on rendered chart images over a long expanding history, which the engine cannot provide: it allows only numpy, pandas and math and about 700 sessions of history.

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
      `python -m pipeline review cnn-attention-chart-timing-chu-2026 --match yes` (or `--match no --note "..."`)

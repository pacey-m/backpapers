# Deep Neural Network Forecasts of the US Equity Premium (`dnn-equity-premium-zhou-2023`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Forecasting the equity premium: Do deep neural network models work? (Xianzheng Zhou, Hui Zhou, Huaigang Long, 2023). https://doi.org/10.61351/mf.v1i1.2
- Found by: openalex (`doi:10.61351/mf.v1i1.2`); text used: open-access PDF (https://mf-journal.com/article/download/2/25), read in memory, references and proofs removed (3,330 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The trading signal is a deep neural network forecast built mainly from macroeconomic, sentiment, IPO, financial-stress and volume data, and trained on decades of expanding-window monthly history. Daily price series cannot supply those inputs, and the engine's window of about 700 sessions is far too short to train the model.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 4 (p. 8) gives only monthly Sharpe ratios (for example 0.33 for DNN+42 and 0.31 for DNN+28 in Panel C, 2011-2016). No annualised Sharpe ratio, return or volatility is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dnn-equity-premium-zhou-2023 --match yes` (or `--match no --note "..."`)

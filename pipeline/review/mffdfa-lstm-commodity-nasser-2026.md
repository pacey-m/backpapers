# MFFDFA-Augmented Attention LSTM for Daily Commodity Direction (`mffdfa-lstm-commodity-nasser-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Multifractal Flexibly Detrended Fluctuation Analysis as Feature Engineering for Attention-Augmented LSTM Commodity Price Forecasting (Ahmad Nasser, Syed M. Abdullah, 2026). https://arxiv.org/abs/2611.35157
- Found by: arxiv (`arxiv:2611.35157`); text used: arXiv HTML (https://arxiv.org/html/2611.35157)
- Model: claude-opus-5-5
- Decision: not_replicable. The trading signal is the sign of next-day forecasts from an attention-augmented LSTM that is trained on most of a ten-year history and fed rolling 500-day multifractal (MFFDFA) features. The engine allows only numpy/pandas/math, deterministic code and about 700 sessions of history, so this deep-learning model cannot be built or trained in it, and the paper's PMEX contract data is not on Yahoo.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.024, annual return: None, annual vol: None
- Where: Table 7, Gold, Hybrid model, Strategy Sharpe (mean over 3 seeds) of the sign-based long/short strategy on the test set. The text calls it annualised, but Table 3 defines it as daily mean over daily std with no annualisation, so the figure may be a per-day ratio; check before publishing.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mffdfa-lstm-commodity-nasser-2026 --match yes` (or `--match no --note "..."`)

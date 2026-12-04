# Frozen Foundation-Model Forecasts with Adaptive Thresholds on Hourly Bitcoin (`tsfm-btc-decision-wolyniak-2026`)

- Outcome: **not_replicable** on 2026-12-04 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609`); text used: arXiv HTML (https://arxiv.org/html/2612.03609)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper trades hourly Bitcoin on forecasts from frozen pretrained time-series foundation models (Chronos, TimesFM, Moirai and others). Those forecasts cannot be computed with numpy, pandas and math from a price window. The engine also has no hourly Bitcoin data: its intraday data covers only US-listed stocks and ETFs from 2016.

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
      `python -m pipeline review tsfm-btc-decision-wolyniak-2026 --match yes` (or `--match no --note "..."`)

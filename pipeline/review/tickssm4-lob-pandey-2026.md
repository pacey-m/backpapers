# Order-Book State Space Model for Short-Horizon Crypto Trading (TickSSM 4) (`tickssm4-lob-pandey-2026`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: TickSSM 4: Bounded-Drive Oscillatory State Space Models for Full Limit Order Book Microstructure Forecasting (Anubhav Pandey, 2026). https://arxiv.org/abs/2612.47039
- Found by: arxiv (`arxiv:2612.47039`); text used: full text (https://arxiv.org/html/2612.47039), read in memory, references and proofs removed (6,371 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy trades 60-second forecasts from a neural network fed with 10-level limit order book snapshots and tick-by-tick trades. Our data has neither order books nor tick data, and the engine cannot train such a model.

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
      `python -m pipeline review tickssm4-lob-pandey-2026 --match yes` (or `--match no --note "..."`)

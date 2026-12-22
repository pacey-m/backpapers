# Order-Flow Toxicity Wavelet Strategy on Binance Perpetuals (`order-flow-toxicity-wavelet-skvorcov-2026`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Does Order-Flow Toxicity Survive Out-of-Sample Validation? A Pre-Registered Walk-Forward Study of Binance Perpetual Futures (Arkadii Skvorcov, 2026). https://doi.org/10.5281/zenodo.25453859
- Found by: openalex (`doi:10.5281/zenodo.25453859`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a LightGBM toxicity classifier built on Binance L2 order-book and trade-level features, and the wavelet strategy layer runs per trade. Daily or 1-minute price bars cannot supply either. The paper also reports that the strategy loses money out of sample.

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
      `python -m pipeline review order-flow-toxicity-wavelet-skvorcov-2026 --match yes` (or `--match no --note "..."`)

# Negative-Funding Crypto Carry with a Distress Filter (`negative-funding-distress-dong-2026`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: When Negative Funding Traps You: Distress Signals, Funding-Interval Compression, and the Limits of Crypto Carry — Evidence from Active and Delisted Perpetual Futures, 2020–2026 (Xia Dong, 2026). https://doi.org/10.5281/zenodo.25588406
- Found by: openalex (`doi:10.5281/zenodo.25588406`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The entry signal is an extreme negative perpetual-futures funding rate, and the funding payments are part of the strategy's return. No free daily price series in the engine provides funding rates, even approximately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.12, annual return: None, annual vol: None
- Where: Abstract, fourth finding: the exploratory distress-score-0 specification in the compounded hourly ledger with a 5 bps fee and no capacity cap (the unfiltered version has a Sharpe of 0.34).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review negative-funding-distress-dong-2026 --match yes` (or `--match no --note "..."`)

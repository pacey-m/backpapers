# Market-Relative 5-Day Ranking Long-Short (proxy for Bi-LSTM-Attention) (`relative-ranking-reversal-ls-kothapalli-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Market-Relative Return Forecasting for Indian Equities with an Explainable Bi-LSTM-Attention Model (Ramesh Chandra Kothapalli, 2026). https://doi.org/10.2139/ssrn.7817598
- Found by: ssrn (`doi:10.2139/ssrn.7817598`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Bi-LSTM-Attention model cannot be trained or reproduced with the engine, and the abstract gives no explicit rule. The tradable core is a daily market-relative cross-sectional ranking of stocks over the last five sessions, so we test a simple price-only proxy on S&P 500 members: a long-short reversal on the 5-day return relative to the cross-sectional mean.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only: daily long-short on the Bi-LSTM-Attention rankings earns 12.3% a year before costs and loses money after 10 bp costs; no Sharpe given.

## Notes from extraction to coding
Decile size = max(1, round(0.1 * number of valid stocks)). Hold no position if fewer than 50 valid stocks. Weights per leg are 0.5 divided by the number of stocks in that leg.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review relative-ranking-reversal-ls-kothapalli-2026 --match yes` (or `--match no --note "..."`)

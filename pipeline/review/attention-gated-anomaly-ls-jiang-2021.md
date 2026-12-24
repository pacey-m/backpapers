# Attention-Gated Momentum Long-Short on S&P 500 Stocks (`attention-gated-anomaly-ls-jiang-2021`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Investor Attention and Asset Pricing Anomalies (Lei Jiang, Jinyu Liu, Lin Peng, Baolian Wang, 2021). https://doi.org/10.1093/rof/rfab032
- Found by: openalex (`doi:10.1093/rof/rfab032`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says anomaly returns are higher after high-attention days. I can test that with a price-based attention proxy (large absolute S&P 500 moves) gating a long-short momentum anomaly on S&P 500 stocks. Details are filled in by assumption, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use SPY's close history to compute abs daily returns; percentile via fraction of the last 250 values <= today's value >= 0.70. Decile size = max(1, floor(n/10)). Return all-zero weights when not high-attention or when fewer than 50 stocks have valid momentum. SPY weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review attention-gated-anomaly-ls-jiang-2021 --match yes` (or `--match no --note "..."`)

# Sentiment-Gated Momentum Long-Short (Proxy for Australian Sentiment Anomalies) (`sentiment-gated-anomaly-ls-zhang-2023`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Investor sentiment and stock market anomalies in Australia (Xinyue Zhang, Emawtee Bissoondoyal‐Bheenick, Angel Zhong, 2023). https://doi.org/10.1016/j.iref.2023.03.024
- Found by: openalex (`doi:10.1016/j.iref.2023.03.024`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says anomaly returns, especially the short legs, are stronger after high-sentiment periods. I test a price-only proxy: a long-short 12-1 momentum anomaly on S&P 500 members, run only when a VIX-based sentiment proxy is high.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights for ^VIX must always be 0. Use only stocks with full 252+1 sessions of history on the decision date. If fewer than 50 valid stocks are available, return all zeros. The decile size is floor(n/10), with a minimum of 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sentiment-gated-anomaly-ls-zhang-2023 --match yes` (or `--match no --note "..."`)

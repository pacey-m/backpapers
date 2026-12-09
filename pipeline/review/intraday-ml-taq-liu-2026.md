# Machine-Learning Forecasts of Five-Minute Stock Returns from Trade and Quote Characteristics (`intraday-ml-taq-liu-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Intraday Characteristics and the Cross-Section of Intraday Stock Returns (Fred Liu, Lars Stentoft, 2026). https://doi.org/10.2139/ssrn.7758639
- Found by: ssrn (`doi:10.2139/ssrn.7758639`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy forecasts five-minute returns of about 2,000 stocks with machine learning models trained on 174 characteristics taken from trade and quote (TAQ) data, such as order flow, depth imbalance and spreads. The engine has no quote or order-book data, no intraday cross-section of the full stock market, and cannot train such models. The only part computable from prices, the autoregressive benchmark, earns nothing net of spreads according to the paper itself.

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
      `python -m pipeline review intraday-ml-taq-liu-2026 --match yes` (or `--match no --note "..."`)

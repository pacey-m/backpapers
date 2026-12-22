# Abnormal Turnover Ratio (Speculative Trading) Decile Spread (`atr-speculative-trading-li-2015`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Speculative Trading and Stock Returns (Pan Li, Ya Tang, Jianguo Xu, 2015). https://doi.org/10.1093/rof/rfv059
- Found by: openalex (`doi:10.1093/rof/rfv059`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal, abnormal turnover ratio, is built from trading volume and turnover (volume relative to shares outstanding), with liquidity components stripped out. The engine's daily data for stocks and the S&P 500 universe carries adjusted closes only, with no volume or share counts. The paper also tests Chinese stocks, which the engine does not cover.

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
      `python -m pipeline review atr-speculative-trading-li-2015 --match yes` (or `--match no --note "..."`)

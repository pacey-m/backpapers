# Risk-Neutral Skewness Option Portfolios (Skewness Assets) (`rn-skewness-option-assets-bali-2013`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: Does Risk-Neutral Skewness Predict the Cross-Section of Equity Option Portfolio Returns? (Turan G. Bali, Scott Murray, 2013). https://doi.org/10.1017/s0022109013000410
- Found by: openalex (`doi:10.1017/s0022109013000410`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is risk-neutral skewness taken from equity option prices, and the returns come from delta- and vega-hedged option portfolios. No free daily price series can supply either, even approximately. Realized skewness from stock prices is a different quantity and would not test the paper's idea.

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
      `python -m pipeline review rn-skewness-option-assets-bali-2013 --match yes` (or `--match no --note "..."`)

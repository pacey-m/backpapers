# Market-State-Conditioned Momentum Long-Short on S&P 500 Stocks (`conditional-momentum-marketstate-cooper-2015`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: New Evidence on Conditional Factor Models (Ilan Cooper, Paulo F. Maio, 2018). https://doi.org/10.1017/s0022109018001606
- Found by: openalex (`doi:10.1017/s0022109018001606`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says conditioning on instruments helps most for momentum anomalies, so I implemented a conditional long-short momentum strategy on S&P 500 members. The strategy is cut back when a lagged market-state instrument signals a bear market.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY must be read from the price window but given weight 0. Drop stocks with NaN in the 252-session window. If fewer than 20 stocks have valid signals, hold nothing. Decile size = floor(n/10), at least 1. Returns are computed from adjusted closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review conditional-momentum-marketstate-cooper-2015 --match yes` (or `--match no --note "..."`)

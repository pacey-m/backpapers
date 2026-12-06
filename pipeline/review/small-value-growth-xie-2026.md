# Small Value minus Small Growth Spread (CAPM Pricing-Error Gradient) (`small-value-growth-xie-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: STYLE-STRUCTURED PRICING ERRORS IN THE CAPM: EVIDENCE FROM U.S. SIZE–BOOK-TO-MARKET PORTFOLIOS (Mingjian Xie, Zhibin Tao, 郭杨, Yu Zhou, 2026). https://doi.org/10.2478/eoik-2026-0064
- Found by: openalex (`doi:10.2478/eoik-2026-0064`); text used: open-access PDF (https://reference-global.com/download/article/10.2478/eoik-2026-0064.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly a CAPM test, but its central finding gives a tradable idea: small value stocks earned positive CAPM alpha and small growth stocks negative alpha, so a long small-value, short small-growth spread can be tested with ETF proxies. It is a static factor tilt with no timing signal, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights {IWN: 0.5, IWO: -0.5} on every month-end rebalance date, including the first one. No warm-up or lookback is needed. Both ETFs trade from 2000, so the full backtest is available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review small-value-growth-xie-2026 --match yes` (or `--match no --note "..."`)

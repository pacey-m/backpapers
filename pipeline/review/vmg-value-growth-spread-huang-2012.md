# Value Minus Growth Spread (China B/M premium, US ETF proxy) (`vmg-value-growth-spread-huang-2012`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Value premium in the Chinese stock market: free lunch or paid lunch? (Yujia Huang, Jiawen Yang, Yongji Zhang, 2012). https://doi.org/10.1080/09603107.2012.720010
- Found by: openalex (`doi:10.1080/09603107.2012.720010`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's value-minus-growth (VMG) premium sorts stocks on book-to-market, which needs accounting data and Chinese A-share stocks. A loose but testable proxy is a long-short spread between US value and growth style ETFs, whose index construction uses B/M, so I chose replicate with low confidence.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Always return weights {IWD: 0.5, IWF: -0.5} on every month-end decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vmg-value-growth-spread-huang-2012 --match yes` (or `--match no --note "..."`)

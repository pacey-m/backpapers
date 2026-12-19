# Long-Short Price Momentum on S&P 500 Stocks (Momentum-Reversal Paper) (`momentum-reversal-size-booth-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: A risk-return explanation of the momentum-reversal “anomaly” (G. Geoffrey Booth, Hung‐Gay Fung, Wai Kin Leung, 2015). https://doi.org/10.1016/j.jempfin.2015.10.007
- Found by: openalex (`doi:10.1016/j.jempfin.2015.10.007`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a long-short portfolio formed on past returns, which can be tested with S&P 500 daily closes. I implemented the standard 12-1 winners-minus-losers rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with insufficient history. If fewer than 50 stocks are rankable, hold cash. Decile size = floor(N/10), at least 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-reversal-size-booth-2015 --match yes` (or `--match no --note "..."`)

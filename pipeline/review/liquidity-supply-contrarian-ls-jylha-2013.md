# Weekly Contrarian Long-Short as Liquidity Provision (`liquidity-supply-contrarian-ls-jylha-2013`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Do Hedge Funds Supply or Demand Liquidity? (Petri Jylhä, Kalle Rinne, Matti Suominen, 2013). https://doi.org/10.1093/rof/rft033
- Found by: openalex (`doi:10.1093/rof/rft033`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rof/article-pdf/18/4/1259/26306847/rft033.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract defines liquidity provision as the return to a long-short contrarian (short-term reversal) strategy in stocks. That strategy can be built from daily S&P 500 closes, so I implement it as a weekly reversal long-short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decision on the last session of each week; use only stocks with a full 6-close window. Names in a leg get equal weights; if fewer than 10 stocks qualify, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review liquidity-supply-contrarian-ls-jylha-2013 --match yes` (or `--match no --note "..."`)

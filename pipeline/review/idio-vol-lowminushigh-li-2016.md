# Low Idiosyncratic Volatility Minus High, S&P 500 Long-Short (`idio-vol-lowminushigh-li-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: The Low-Volatility Anomaly: Market Evidence on Systematic Risk vs. Mispricing (Xi Li, Rodney N. Sullivan, Luis García‐Feijóo, 2016). https://doi.org/10.2469/faj.v72.n1.6
- Found by: openalex (`doi:10.2469/faj.v72.n1.6`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes sorting stocks on idiosyncratic volatility and finding that low-volatility portfolios earn high returns. This can be tested as a long-short quintile sort on S&P 500 members using daily prices only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing data in the window. Use simple daily returns. Quintiles are computed on the stocks that remain. If fewer than 50 stocks remain, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review idio-vol-lowminushigh-li-2016 --match yes` (or `--match no --note "..."`)

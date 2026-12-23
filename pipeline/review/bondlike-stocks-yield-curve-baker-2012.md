# Bond-like Stocks Timed by the Yield Curve Slope (`bondlike-stocks-yield-curve-baker-2012`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Comovement and Predictability Relationships Between Bonds and the Cross-section of Stocks (Malcolm P. Baker, Jeffrey A. Wurgler, 2012). https://doi.org/10.1093/rapstu/ras002
- Found by: openalex (`doi:10.1093/rapstu/ras002`); text used: abstract only (open-access PDF: GET https://archive.nyu.edu/bitstream/2451/26447/2/FIN-05-040.pdf failed: HTTP Error 503: Service Temporarily Unavailable)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says yield-curve variables that predict bond returns also predict returns on bond-like (low-volatility, large, dividend-paying) stocks. That can be tested with the Treasury yield curve from Yahoo index tickers plus a volatility sort of S&P 500 stocks.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Ignore NaN columns. Weights for ^TNX and ^IRX must be 0. If the signal data is missing, return all-zero weights. Quintile size = floor(n/5) with n at least 50. If ^IRX is NaN on a day, forward-fill the last value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bondlike-stocks-yield-curve-baker-2012 --match yes` (or `--match no --note "..."`)

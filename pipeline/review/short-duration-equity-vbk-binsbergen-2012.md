# Short-Duration Equity: Value Minus Growth Proxy for Dividend Strips (`short-duration-equity-vbk-binsbergen-2012`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: On the Timing and Pricing of Dividends (Jules H. van Binsbergen, Michael W. Brandt, Ralph S. J. Koijen, 2012). https://doi.org/10.1257/aer.102.4.1596
- Found by: openalex (`doi:10.1257/aer.102.4.1596`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Dividend strips cannot be traded with free data, but the paper's main finding is that short-duration equity earns higher Sharpe ratios and CAPM-adjusted returns than the long-duration index. A value-minus-growth ETF spread is a loose, testable proxy for that finding.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are +0.5 IWD and -0.5 IWF at every month-end. Start trading once both tickers have a price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review short-duration-equity-vbk-binsbergen-2012 --match yes` (or `--match no --note "..."`)

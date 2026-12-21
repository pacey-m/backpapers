# Fund-Flow Momentum: Cross-Sectional Stock Momentum Long-Short (`flow-momentum-sp500-vayanos-2013`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: An Institutional Theory of Momentum and Reversal (Dimitri Vayanos, Paul Woolley, 2013). https://doi.org/10.1093/rfs/hht014
- Found by: openalex (`doi:10.1093/rfs/hht014`); text used: abstract only (open-access PDF: HTTP 403 for https://www.nber.org/system/files/working_papers/w14523/w14523.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. The calibrated momentum and value (long-term reversal) strategies it describes can be approximated with a standard cross-sectional 12-1 momentum long-short on point-in-time S&P 500 stocks.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 252-session and 21-session lookbacks on rows, not calendar dates. Skip stocks with NaN in the window. If fewer than 50 stocks are valid, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review flow-momentum-sp500-vayanos-2013 --match yes` (or `--match no --note "..."`)

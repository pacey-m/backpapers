# Beta-Sorted Long-Short (Betting Against Beta), S&P 500 (`beta-sorted-ls-cederburg-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Does It Pay to Bet Against Beta? On the Conditional Performance of the Beta Anomaly (Scott Cederburg, Michael S. O’Doherty, 2016). https://doi.org/10.1111/jofi.12383
- Found by: openalex (`doi:10.1111/jofi.12383`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a beta-sorted long-short portfolio (high-beta minus low-beta stocks). This can be built from daily S&P 500 member prices and SPY; the abstract gives no portfolio-construction details, so I filled them in with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use return series from adjusted closes. Drop stocks with missing data in the window. Monthly rebalance at the last session of each month; weights are targets for the next session close. If fewer than 50 stocks are valid, hold no positions. SPY weight must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review beta-sorted-ls-cederburg-2016 --match yes` (or `--match no --note "..."`)

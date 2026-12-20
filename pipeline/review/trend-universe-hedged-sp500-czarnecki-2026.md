# Point-in-time Equity Trend Following Hedged Against the Index (`trend-universe-hedged-sp500-czarnecki-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Historical universe contamination in an adaptive trend-following backtest: Evidence from Australian equities (Marek Czarnecki, 2026). https://doi.org/10.1016/j.finr.2026.100209
- Found by: openalex (`doi:10.1016/j.finr.2026.100209`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S3050700626001192/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes an ASX 200 trend-following strategy with walk-forward parameter selection. The rule can be approximated on point-in-time S&P 500 members with a standard moving-average trend rule, hedged against the index to mirror the paper's benchmark-relative framing.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Exclude SPY from the long book. Skip stocks with NaN prices in the last 200 sessions. Cap each long weight at 0.05 and leave any remainder in cash. The hedge equals minus the sum of the long weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trend-universe-hedged-sp500-czarnecki-2026 --match yes` (or `--match no --note "..."`)

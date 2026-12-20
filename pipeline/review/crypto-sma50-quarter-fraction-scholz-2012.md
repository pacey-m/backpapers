# Crypto 50-day SMA Long/Short with Small Fixed Fraction (`crypto-sma50-quarter-fraction-scholz-2012`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Size matters! How position sizing determines risk and return of technical timing strategies (Peter Scholz, 2012). https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf
- Found by: openalex (`title:size matters how position sizing determines risk and return of technical timing strategies#crypto-sma-long-short-with-small-fixed-fraction`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto SMA long/short with small fixed fraction: Long or short BTC-USD and ETH-USD against their 50-day SMA, with a fixed fraction of 0.25 of NAV per coin, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes SMA long/short timing with fixed-fraction position sizing, which can be tested directly on BTC-USD and ETH-USD daily closes. It uses a different asset class from the paper's main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are recomputed daily to +/-0.25 per coin. Use pandas rolling(50).mean() on closes including today's. A coin with NaN SMA gets weight 0. Do not return 'no change'; return the full target weights each day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-sma50-quarter-fraction-scholz-2012 --match yes` (or `--match no --note "..."`)

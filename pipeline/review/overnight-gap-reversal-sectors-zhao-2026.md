# Overnight Gap Reversal in US Sector ETFs (long-short -OVN 126d) (`overnight-gap-reversal-sectors-zhao-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: The Overnight Gap Reversal Anomaly in US Equity Sectors: Microstructure Evidence, Multi-Factor Alpha, and Portable Alpha Integration with Multi-Asset Risk Parity (2000–2026) (Shaofeng Zhao, 2026). https://doi.org/10.5281/zenodo.25434509
- Found by: openalex (`doi:10.5281/zenodo.25434509`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a clear rule: a long-short sector ETF portfolio ranked on trailing 126-day cumulative overnight return. This can be built from daily open and close bars of the Select Sector SPDRs. Rebalance frequency, leg size and weighting are not in the abstract, so they are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the daily-bar intraday mode (decision at 'close'). Compute overnight returns from open and previous close using adjusted data. Act only on the last session of each calendar month; otherwise return no change. Skip the decision if fewer than 127 sessions of history are available. Break ties by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review overnight-gap-reversal-sectors-zhao-2026 --match yes` (or `--match no --note "..."`)

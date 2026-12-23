# June-to-December Small-Minus-Large Spread (Valuation Seasonality) (`jun-dec-small-minus-large-spread-chen-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: A Valuation Study of Stock Market Seasonality and the Size Effect (Chen Zhiwu, Jan Jindra, 2010). https://doi.org/10.3905/jpm.2010.36.3.078
- Found by: openalex (`doi:10.3905/jpm.2010.36.3.078#small-minus-large-summer-to-december-decline`); text used: abstract only (no open full text)
- One of several strategies in this paper: Small-minus-large summer-to-December decline: Short IWM and long SPY (equal notional, 1.0 each) from the last session of June to the last session of December, flat otherwise, reflecting the paper's finding that small caps show the sharpest valuation decline from June to December. Rebalance monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's finding that small caps show the sharpest valuation decline from June to December (relative to large caps) can be turned into a simple calendar spread of short IWM and long SPY. This is a different signal and window from the market-wide valuation-timing entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end, if month is 6-11 return SPY=+1, IWM=-1; otherwise both 0. No state needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review jun-dec-small-minus-large-spread-chen-2010 --match yes` (or `--match no --note "..."`)

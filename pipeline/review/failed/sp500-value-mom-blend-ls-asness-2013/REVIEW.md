# S&P 500 Value-Momentum Rank Blend Long-Short (Long-Term Reversal as Value) (`sp500-value-mom-blend-ls-asness-2013`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Value and Momentum Everywhere (Clifford S. Asness, Tobias J. Moskowitz, Lasse Heje Pedersen, 2013). https://doi.org/10.1111/jofi.12021
- Found by: openalex (`doi:10.1111/jofi.12021#s-p-500-stock-value-momentum-blend`); text used: abstract only (no open full text)
- One of several strategies in this paper: S&P 500 stock value-momentum blend: Monthly long-short on S&P 500 members: 50/50 rank blend of 12-1 momentum and long-term reversal (about 650 sessions back to 126 back), top decile long and bottom decile short, dollar-neutral.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's stock value (proxied by long-term reversal) and momentum composite can be built from daily S&P 500 member prices as a dollar-neutral long-short decile strategy, distinct from the main multi-asset entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rank only stocks with non-NaN prices over the full window. Use iloc positions on the closes frame: momentum = p[-22]/p[-253]-1 (that is, t-21 over t-252); reversal = p[-127]/p[-651]-1 (t-126 over t-650) if available. Decile size = max(1, floor(n/10)). Weights sum to +1 long and -1 short. Return an empty or zero weight for SP500 columns not selected.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 651 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sp500-value-mom-blend-ls-asness-2013 --match yes` (or `--match no --note "..."`)

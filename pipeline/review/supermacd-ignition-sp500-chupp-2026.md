# SuperMACD Histogram Ignition on S&P 500 Stocks (`supermacd-ignition-sp500-chupp-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: SuperMACD: Eliminating Oscillator Whipsaws via Continuous Multi-Horizon Histogram Ignition (Richard Chupp, 2026). https://doi.org/10.2139/ssrn.7798579
- Found by: ssrn (`doi:10.2139/ssrn.7798579`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a price-only multi-horizon MACD ensemble rule that can be implemented on S&P 500 stocks with daily closes. Unstated details are filled with standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute EMAs with pandas ewm(span=n, adjust=False) on the full available window. Need state of existing positions (entry side) to apply hold/exit logic; return no change is not needed since weights are recomputed each day from the held set. Drop NaN columns. Cap gross at 1.5.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: weights_sane: 2017-12-28: weights() raised ValueError: Can only compare identically-labeled (both index and columns) DataFrame objects | deterministic: 2017-12-28: weights() raised ValueError: Can only compare identically-labeled (both index and columns) DataFrame objects | no_input_mutation: weights() raised ValueError: Can only compare identically-labeled (both index and columns) DataFrame objects

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review supermacd-ignition-sp500-chupp-2026 --match yes` (or `--match no --note "..."`)

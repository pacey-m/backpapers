# Relative COVOL Index Timing of Bitcoin (`relative-covol-index-btc-pham-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Good versus bad COVOL in cryptocurrency markets: A measure of asymmetric common volatility (Son Duy Pham, Weihao Han, Thao Nguyen Thac Thanh, Linh Pham, Hung X. Do, 2026). https://doi.org/10.1016/j.intfin.2026.102432
- Found by: openalex (`doi:10.1016/j.intfin.2026.102432`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a Relative COVOL Index (good minus bad common volatility) used for dynamic trading. A price-only proxy built from upside versus downside common volatility across major coins can be tested.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the coins that have no NaN in the current 30-day window, and require at least 5 of them. If fewer are available, or the smoothed RCI is not computable, hold cash. The good and bad sums use r_i*m on the respective days, averaged over coins; if good+bad == 0, set RCI to 0. Return the weight for BTC-USD only; all other instruments get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review relative-covol-index-btc-pham-2026 --match yes` (or `--match no --note "..."`)

# One-Percent Filter Rule on Multi-Asset Futures (`filter-futures-fama-1966`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Filter Rules and Stock-Market Trading (Eugene F. Fama, Marshall E. Blume, 1966). https://doi.org/10.1086/294849
- Found by: openalex (`doi:10.1086/294849#filter-rule-on-multi-asset-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Filter rule on multi-asset futures: Apply a long-short filter rule with a 1% filter (long after a 1% rise from the latest low, short after a 1% fall from the latest high) with daily rebalancing and equal notional weights to futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6B=F and 6A=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The filter rule needs only daily closes, and every market requested is available as a CME future. Applying it to a diversified futures set gives a different return stream from the stock-based main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the state from the whole supplied window on every call, so no state is stored between calls. Each market is handled independently on its own non-missing closes. Skip any non-positive price as well as NaN. A market with fewer than 2 valid closes gets weight 0. Comparisons are inclusive (>= and <=); a tiny tolerance such as 1e-12 for floating point is fine. While flat, update the running high and low with the current close before testing the triggers; both cannot fire on the same close in a way that matters, but test the long trigger first. If a market has no price on the decision date, use the state as of its last valid close. Do not return 'no change'; return the full weight vector each session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review filter-futures-fama-1966 --match yes` (or `--match no --note "..."`)

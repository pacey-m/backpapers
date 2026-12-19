# Forward-Rate Spread Timing of Treasury Bonds (`forward-spread-bond-timing-thornton-2012`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Out-of-Sample Predictions of Bond Excess Returns and Forward Rates: An Asset Allocation Perspective (Daniel L. Thornton, Giorgio Valente, 2012). https://doi.org/10.1093/rfs/hhs069
- Found by: openalex (`doi:10.1093/rfs/hhs069`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract, the paper builds forward-rate-based forecasts of bond excess returns and uses them in a dynamic allocation. A forward-rate spread signal can be built from free Treasury yield indices and traded through a Treasury ETF, so it is testable as a proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Yahoo yield indices (^IRX, ^FVX, ^TNX) are quoted in percent. If values look like yield x10 (e.g. above 20), divide by 10. Forward-fill missing yield values. Use only the rows available up to the decision date, and compute the median over the last 500 sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review forward-spread-bond-timing-thornton-2012 --match yes` (or `--match no --note "..."`)

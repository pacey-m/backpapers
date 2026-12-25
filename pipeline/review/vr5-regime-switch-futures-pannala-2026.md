# Variance-Ratio Regime Switch on Multi-Asset Futures (`vr5-regime-switch-futures-pannala-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: When Are Stock Markets Predictable? Evidence Across Time, Firm Size, and Market Development (Harshi Pannala, 2026). https://doi.org/10.67194/ajfys.v3i1.001
- Found by: openalex (`doi:10.67194/ajfys.v3i1.001#variance-ratio-regime-switch-on-equity-index-futures`); text used: open-access PDF (https://ajfys.org/papers/211971fa-8510-4e36-a057-e103f43fa8b1.pdf), read in memory
- One of several strategies in this paper: Variance-ratio regime switch on equity index futures: Daily on ES=F, NQ=F, ZN=F and GC=F: compute a rolling 250-day VR(5) for each market. Go with the 5-day return sign when VR>1.05, against it when VR<0.95, and stay flat otherwise.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's variance-ratio regime idea can be turned into a rule: trade short-term momentum or reversal depending on a rolling VR(5), applied to futures across equity indices, Treasuries and gold. This is distinct from the main entry, which uses lead-lag on cap sizes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports variance ratios only, no trading performance.

## Notes from extraction to coding
Use log returns of the back-adjusted close series (ratios, not levels). Need at least 255 sessions of history before the first signal; before that, hold zero. Overlapping 5-day sums should be computed from the same 250-day window (about 246 overlapping sums). Weights are never normalised by the number of active markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vr5-regime-switch-futures-pannala-2026 --match yes` (or `--match no --note "..."`)

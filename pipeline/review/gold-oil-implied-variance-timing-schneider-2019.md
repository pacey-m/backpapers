# Implied-Variance Timing in Gold and Crude Oil (`gold-oil-implied-variance-timing-schneider-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: (Almost) Model‐Free Recovery (Paul Georg Schneider, Fabio Trojani, 2019). https://doi.org/10.1111/jofi.12737
- Found by: openalex (`doi:10.1111/jofi.12737#implied-variance-timing-on-gold-and-crude-oil`); text used: abstract only (no open full text)
- One of several strategies in this paper: Implied-variance timing on gold and crude oil: Each month, hold GLD (signal ^GVZ) and USO (signal ^OVX), 50% each, only while that market's option-implied variance is above its own 504-session median, otherwise cash. This applies the recovered-premium timing idea to commodities instead of US equities.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested variant only needs daily closes of GLD, USO and the implied-volatility indices ^GVZ and ^OVX. It trades different markets on different signals from the main entry, although it is a loose extension of the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Forward-fill ^GVZ and ^OVX on the price frame's sessions, drop the leading NaNs, then take the last 504 values. The current value is included in the median. Treat the two slices independently, so missing data in one does not affect the other. Always return an explicit weight (0 or 0.5) for GLD and USO at each month-end, not 'no change'. The paper year is set to 2019 (journal issue); it appeared online in November 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gold-oil-implied-variance-timing-schneider-2019 --match yes` (or `--match no --note "..."`)

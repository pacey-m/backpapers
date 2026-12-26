# Trend-Filtered Risk Parity on Global Futures (`trend-risk-parity-guilleminot-2014`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Risk- versus Trend-Driven Global TacticalAsset Allocation (Benoît Guilleminot, Jean‐Jacques Ohana, Steve Ohana, 2014). https://doi.org/10.3905/jpm.2014.40.3.021
- Found by: openalex (`doi:10.3905/jpm.2014.40.3.021`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a risk-parity allocation across equity, bond, commodity and currency futures with a trend filter that cuts falling assets. This can be tested directly with daily futures prices, with the unstated parameters filled by standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple daily returns of the back-adjusted series. Forward-fill isolated missing closes before computing returns. A market with missing or zero volatility is treated as not eligible. Compute the covariance scaling on all eligible markets before applying the trend filter, then apply the gross cap, then the filter. Every market not selected gets weight 0. If no market is eligible, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trend-risk-parity-guilleminot-2014 --match yes` (or `--match no --note "..."`)

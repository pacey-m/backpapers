# Trend-Component Multi-Asset Allocation with Jump Filter (`trend-jump-multiasset-wei-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Multiscale spillovers and portfolio management in major assets: insights from a Jump, Oscillation and Trend decomposition (Jiajia Wei, Wang Gao, Yaya Su, Hongwei Zhang, 2026). https://doi.org/10.1057/s41599-026-09404-0
- Found by: openalex (`doi:10.1057/s41599-026-09404-0`); text used: abstract only (open-access PDF: GET https://www.nature.com/articles/s41599-026-09404-0_reference.pdf failed: HTTP Error 503: Backend is unhealthy)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes splitting prices into trend, oscillation and jump parts and allocating across major asset classes. I implemented a simplified multi-asset trend-component rule with a jump filter, built from the abstract alone.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 250 sessions ending 11 sessions before the decision date for the jump-detection std (excluding the last 10 sessions). Need about 300 sessions of history. EMA via pandas ewm(span=50, adjust=False).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trend-jump-multiasset-wei-2026 --match yes` (or `--match no --note "..."`)

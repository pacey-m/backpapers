# SOXL FOMC-Day Node-Pulse Support-Bid Scalp (`soxl-fomc-node-pulse-han-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: SOXL · Dec 09 FOMC Node-Pulse Trade (韩英善, 2026). https://doi.org/10.5281/zenodo.25029890
- Found by: openalex (`doi:10.5281/zenodo.25029890`); text used: full text (https://zenodo.org/records/25029891/files/FHAT_TN_083.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper reviews one discretionary SOXL trade. Its method relies on a hand-picked historical analog day, the author's real-time money inflow/outflow ratio and a resting limit order with an exit within seconds to minutes, none of which our price bars and engine can reproduce.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review soxl-fomc-node-pulse-han-2026 --match yes` (or `--match no --note "..."`)

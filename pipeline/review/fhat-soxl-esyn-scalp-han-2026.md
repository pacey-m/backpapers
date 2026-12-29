# FHAT Scenario-Based SOXL and ESYN Pullback Scalping (`fhat-soxl-esyn-scalp-han-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: FHAT Technical Note 087: Trapped Dec 14? No - If Prepared Well in Advance (韩英善, 2026). https://doi.org/10.5281/zenodo.25215543
- Found by: openalex (`doi:10.5281/zenodo.25215543`); text used: full text (https://zenodo.org/records/25215544/files/FHAT_TN_087.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper is a one-day audit of discretionary trades that depend on a Money Flow Ratio built from order-size-classified flow, hand-picked analogs and limit orders held for 2 and 26 seconds. None of this can be reproduced from our daily or 1-minute price and volume bars.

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
      `python -m pipeline review fhat-soxl-esyn-scalp-han-2026 --match yes` (or `--match no --note "..."`)

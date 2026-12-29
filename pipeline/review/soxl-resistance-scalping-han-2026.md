# SOXL Resistance-Zone Scalping with Conditional Order Cancellation (`soxl-resistance-scalping-han-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: FHAT Technical Note 070: Risk Governance in Leveraged ETFs — Preventing Entrapment through Historical Analog, Resistance-Zone Scalping, and Conditional Order Cancellation (SOXL, November 19, 2026) (韩英善, 2026). https://doi.org/10.5281/zenodo.24384966
- Found by: openalex (`doi:10.5281/zenodo.24384966`); text used: full text (https://zenodo.org/records/24384967/files/FHAT_TN_070.pdf), read in memory, references and proofs removed (521 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper is a one-day audit of discretionary SOXL trading that relies on second-level fills, premarket prices, intraday money flow and a hand-picked historical analog. It defines no complete entry and exit rule that our data and engine could carry out.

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
      `python -m pipeline review soxl-resistance-scalping-han-2026 --match yes` (or `--match no --note "..."`)

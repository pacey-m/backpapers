# SNXX Three-Tier 4H Moving-Average Staging Plan (`snxx-three-tier-4h-staging-han-2026`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: FHAT Technical Note 021: SNXX 260928 — Nocturnal Ignition Referee, Three-Tier 4H Hierarchy, and Cash-Session Staging Protocol (韩英善, 2026). https://doi.org/10.6084/m9.figshare.34005759
- Found by: openalex (`doi:10.6084/m9.figshare.34005759`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The note is a two-day discretionary pre-registration for one very young leveraged ETF (SNXX, tracking SNDK, which only listed in 2025). It relies on limit-order fills at 4H moving-average levels, KOSPI and SOXL cross-checks, and an intraday cancel cutoff. The engine cannot test that, and SNXX has nowhere near the 3 years of history required.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review snxx-three-tier-4h-staging-han-2026 --match yes` (or `--match no --note "..."`)

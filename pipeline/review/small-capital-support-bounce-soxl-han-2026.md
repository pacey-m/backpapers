# Small-Capital Stress-Less Support Bounce on SOXL (`small-capital-support-bounce-soxl-han-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: FHAT Technical Note #097: FHAT Small-Capital Stress Less Strategy: SOXL, SOXS & CPHI — December 22, 2026 (韩英善, 2026). https://doi.org/10.5281/zenodo.25549479
- Found by: openalex (`doi:10.5281/zenodo.25549479`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a discretionary case study of six SOXL/SOXS/CPHI trades with planned entries at support, target exits and stops. A systematic support-bounce rule on SOXL with fixed target, stop and time exit is testable with daily closes, though only as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track entry date and entry price from the engine's position info. Decision at close of day t, fills at close of t+1 per the engine. Do not re-enter on the same day as an exit. Need at least 21 sessions of history. Exit conditions are checked on decision closes against the entry close; the held-days count uses sessions since entry.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review small-capital-support-bounce-soxl-han-2026 --match yes` (or `--match no --note "..."`)

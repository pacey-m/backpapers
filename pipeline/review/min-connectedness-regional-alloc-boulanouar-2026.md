# Minimum-Connectedness Regional Equity Allocation (correlation proxy) (`min-connectedness-regional-alloc-boulanouar-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Shock transmission and portfolio trade-offs in ESG–Shariah and Islamic equity markets (Zakaria Boulanouar, Ahmed Ghorbel, Fahmi Ghallabi, Saqib Farid, 2026). https://doi.org/10.1016/j.frl.2026.111150
- Found by: openalex (`doi:10.1016/j.frl.2026.111150`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its minimum-connectedness allocation across screened equity indices can be approximated with a rolling-correlation proxy on liquid regional equity ETFs. The ESG–Shariah and Islamic indices themselves are not on Yahoo, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly returns come from the last close of each ISO week in the 700-session window (about 140 weeks, so 104 weeks is available). Skip the decision if fewer than 104 weekly returns exist. Handle NaN correlations by dropping that ETF for the date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review min-connectedness-regional-alloc-boulanouar-2026 --match yes` (or `--match no --note "..."`)

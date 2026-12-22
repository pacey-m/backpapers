# Intra-week trend rule on South Africa (EZA) (`intraweek-trend-eza-makatjane-2022`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Examining stylized facts and trends of FTSE/JSE TOP40: a parametric and Non-Parametric approach (Katleho Daniel Makatjane, Ntebogang Dinah Moroke, 2022). https://doi.org/10.3934/dsfe.2022015
- Found by: openalex (`doi:10.3934/dsfe.2022015`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports intra-week trend effects in the FTSE/JSE Top40, and I turned that into a simple weekday trend rule on the iShares MSCI South Africa ETF (EZA). All details are my own assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The weekday comes from the decision date index. Each week, track the last session of the previous week as the reference close. If the weekly history is incomplete at the start, return no change. Never hold over the weekend.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intraweek-trend-eza-makatjane-2022 --match yes` (or `--match no --note "..."`)

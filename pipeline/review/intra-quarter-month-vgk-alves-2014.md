# Intra-Quarter Month Seasonality in European Equities (`intra-quarter-month-vgk-alves-2014`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Evidence for the seasonality of European equity fund performance (Carlos Francisco Ferreira Alves, 2014). https://doi.org/10.1080/13504851.2014.914137
- Found by: openalex (`doi:10.1080/13504851.2014.914137`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract only reports seasonality in European equity fund performance, but the intra-quarter pattern can be turned into a monthly calendar rule on a European equity ETF. Details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On the last session of month m, look at month m+1 (calendar). Weight 0 if m+1 in {1,4,7,10}, else 1.0. Weights are for VGK only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intra-quarter-month-vgk-alves-2014 --match yes` (or `--match no --note "..."`)

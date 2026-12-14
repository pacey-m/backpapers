# Stop-Managed Selling of Far OTM 0DTE Options (`odte-tail-stops-klein-2026`)

- Outcome: **not_replicable** on 2026-12-14 (AI-generated, unverified)
- Paper: Containing 0DTE Tail Risk: Stop-Managed Selling of Far Out-of-the-Money Options (Joshua Klein, 2026). https://doi.org/10.5281/zenodo.24942066
- Found by: openalex (`doi:10.5281/zenodo.24942066`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy sells far out-of-the-money 0DTE options (naked or as credit spreads) with stops measured against option credits, and it is tested on 1-minute NBBO option quotes and the OPRA trade tape. The engine has no options data, and the paper withholds its exact parameters.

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
      `python -m pipeline review odte-tail-stops-klein-2026 --match yes` (or `--match no --note "..."`)

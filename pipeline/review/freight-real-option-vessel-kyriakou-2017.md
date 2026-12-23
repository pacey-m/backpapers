# Real Option Timing of Bulk Shipping Vessel Investment (`freight-real-option-vessel-kyriakou-2017`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Income uncertainty and the decision to invest in bulk shipping (Ioannis Kyriakou, Panos K. Pouliasis, Nikos C. Papapostolou, Nikos K. Nomikos, 2017). https://doi.org/10.1111/eufm.12132
- Found by: openalex (`doi:10.1111/eufm.12132`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/17134/1/MS160964_COMPLETE_CRO.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a real-options valuation of bulk shipping vessels calibrated on freight option implied volatilities, Baltic Exchange indices and vessel prices. It gives no trading signal, and its inputs are not available as free daily price series.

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
      `python -m pipeline review freight-real-option-vessel-kyriakou-2017 --match yes` (or `--match no --note "..."`)

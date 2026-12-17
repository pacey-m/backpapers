# Country-Specific High-Minus-Low ESG Spread (G7) (`esg-spread-factor-simsek-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Sustainability in Asset Pricing: The Role of ESG Scores in G7 Economies (Oğuz Şimşek, Serkan Çankaya, 2026). https://doi.org/10.3390/ijfs14110312
- Found by: openalex (`doi:10.3390/ijfs14110312`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a factor-regression study of an ESG-sorted high-minus-low spread, built from Refinitiv firm-level ESG scores. Free daily prices cannot reconstruct those scores, and ESG ETFs against broad-market ETFs would be a loose, near-passive proxy that does not test the paper's sorting signal.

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
      `python -m pipeline review esg-spread-factor-simsek-2026 --match yes` (or `--match no --note "..."`)

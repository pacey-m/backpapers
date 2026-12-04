# Asset-Purity Conviction Engine: Tier 1 Structural Compounders over Tier 2 Legacy Incumbents (`asset-purity-tiers-natarajan-2026`)

- Outcome: **not_replicable** on 2026-12-04 (AI-generated, unverified)
- Paper: Beyond 'Spray at Random and Pray for Multi-Bagger Returns': Re-Engineering Portfolio Evaluation and Selection via the Asset-Purity Conviction Engine (Foundational Architecture) (Chockalingam Natarajan, 2026). https://doi.org/10.5281/zenodo.24708230
- Found by: openalex (`doi:10.5281/zenodo.24708230`); text used: open-access PDF (https://zenodo.org/records/24708231/files/Asset_Purity_Conviction_Engine_Series1_Working_Paper_Zenodo-Final.pdf), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's selection rule is to hold stocks, or funds full of stocks, that a proprietary and largely qualitative 5-factor gate places in 'Tier 1'. That gate needs moats, governance, accounting, forward earnings forecasts and look-through fund holdings, none of which daily ETF prices can reproduce. A fixed sector-ETF tilt would only be a static allocation chosen with 2026 hindsight, not a test of the signal.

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
      `python -m pipeline review asset-purity-tiers-natarajan-2026 --match yes` (or `--match no --note "..."`)

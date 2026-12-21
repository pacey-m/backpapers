# Yen Carry Trade Basket (long high-yield G10 vs JPY) (`jpy-carry-basket-kwait-2026`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Jump Diffusion and Brownian Motion for Examining BRIC Countries Carry (Marc L Kwait, Lucjan T. Orłowski, 2026). https://doi.org/10.20944/preprints202611.0603.v1
- Found by: openalex (`doi:10.20944/preprints202611.0603.v1`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract alone, the paper studies the JPY carry trade (long a higher-yielding currency against the yen, including interest earned). The engine's G10 forex data with interest-rate differentials supports this directly. The jump-diffusion and Brownian-motion forecasting models cannot be rebuilt from the abstract, so I test the underlying carry trade instead.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If no pair is eligible, hold all weights at zero. All weights are non-negative.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review jpy-carry-basket-kwait-2026 --match yes` (or `--match no --note "..."`)

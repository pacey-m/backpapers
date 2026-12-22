# Carbon Premium: High-Emission Minus Low-Emission Sector Spread (`carbon-premium-sector-spread-bolton-2019`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Do Investors Care about Carbon Risk? (Patrick Bolton, Marcin T. Kacperczyk, 2019). https://doi.org/10.1016/j.jfineco.2021.05.008
- Found by: openalex (`doi:10.1016/j.jfineco.2021.05.008`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w26968)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's signal is firm-level CO2 emissions, which free price data cannot supply. Sector ETFs are a rough proxy, because emissions are concentrated in energy, utilities and materials, so I implemented a static high-carbon versus low-carbon sector spread at low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights, rebalanced monthly. Each long leg is +1/6 and each short leg is -1/6. Sum of absolute weights is 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carbon-premium-sector-spread-bolton-2019 --match yes` (or `--match no --note "..."`)

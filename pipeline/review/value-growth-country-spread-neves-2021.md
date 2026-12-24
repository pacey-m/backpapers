# Value minus Growth Spread in the US, Japan and Europe (ETF proxies) (`value-growth-country-spread-neves-2021`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Value and growth stock returns: international evidence (JES) (Maria Elisabete Neves, Mário Abreu Pinto, Carla Fernandes, Elisabete Fátima Simões Vieira, 2021). https://doi.org/10.1108/ijaim-05-2021-0097
- Found by: openalex (`doi:10.1108/ijaim-05-2021-0097`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract compares value and growth stock returns across countries; this can be tested as a long-short value-minus-growth spread using country-level value and growth ETFs, which are free daily price series. Details are assumed from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Instruments list includes EWJ, EZU, VGK only as unused; if the engine requires every listed instrument to be used, drop them and trade only IWD, IWF, IVE, IVW. Weights: +0.25 IWD, -0.25 IWF, +0.25 IVE, -0.25 IVW.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-growth-country-spread-neves-2021 --match yes` (or `--match no --note "..."`)

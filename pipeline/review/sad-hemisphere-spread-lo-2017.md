# SAD Hemisphere Seasonal Spread (Northern vs Southern Country ETFs) (`sad-hemisphere-spread-lo-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Impact of Seasonal Affective Disorder on Financial Analysts (Kin Lo, Serena Shuo Wu, 2017). https://doi.org/10.2308/accr-51953
- Found by: openalex (`doi:10.2308/accr-51953`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says SAD drives a fall/winter seasonal in equity returns, which Kamstra-style logic turns into a tradable north-versus-south hemisphere country-ETF spread. Only the abstract is available, so the rule is our own assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On the last session of each month, use the next calendar month to choose the regime. Weights are +/-0.125 per ETF. Do not trade if any ticker lacks data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sad-hemisphere-spread-lo-2017 --match yes` (or `--match no --note "..."`)

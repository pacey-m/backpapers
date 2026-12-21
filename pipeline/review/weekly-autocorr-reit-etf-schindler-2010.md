# Weekly Serial-Correlation Rule on Securitized Real Estate ETFs (`weekly-autocorr-reit-etf-schindler-2010`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Testing the Predictability and Efficiency of Securitized Real Estate Markets (Felix Schindler, Nico B. Rottke, Roland Füss, 2010). https://doi.org/10.1080/10835547.2010.12089867
- Found by: openalex (`doi:10.1080/10835547.2010.12089867`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says weekly securitized real estate prices are not a random walk and that a trading strategy can beat buy-and-hold, so I implemented a weekly serial-correlation rule on real estate ETFs, with the details as my own assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decision on the last session of the week; the first decision needs two weekly closes. Weights are +1/3 or -1/3 per ETF. Rank order does not matter. Use the sign of the latest weekly return only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekly-autocorr-reit-etf-schindler-2010 --match yes` (or `--match no --note "..."`)

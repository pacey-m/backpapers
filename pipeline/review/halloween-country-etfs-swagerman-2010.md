# Halloween Effect: Sell in May Across Country ETFs (`halloween-country-etfs-swagerman-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Multi-National Evidence On Calendar Patterns In Stock Returns: An Empirical Case Study On Investment Strategy And The Halloween Effect (Dirk M. Swagerman, Ivan Novakovic, 2010). https://EconPapers.repec.org/RePEc:ibf:ijbfre:v:4:y:2010:i:4:p:23-42
- Found by: openalex (`title:multi national evidence on calendar patterns in stock returns an empirical case study on investment strategy and the halloween effect`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Sell in May rule needs only month-end prices, so it can be tested on country ETFs, even though only the abstract is available. The rule is implemented from the abstract alone, and several details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the month of the decision date (the last session of each month). If month is in {10,11,12,1,2,3}, hold equal weight 1/N over ETFs with valid prices; otherwise return all zeros. ETFs lacking data at a date are dropped and the weights renormalised. EWD, EWS and the other listed ETFs have traded since well before 2016.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-country-etfs-swagerman-2010 --match yes` (or `--match no --note "..."`)

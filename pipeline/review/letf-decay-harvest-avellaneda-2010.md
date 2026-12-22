# Leveraged ETF Variance-Drag Harvest (Long Index, Short 2x LETF) (`letf-decay-harvest-avellaneda-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Path-Dependence of Leveraged ETF Returns (Marco Avellaneda, Stanley Zhang, 2010). https://doi.org/10.1137/090760805
- Found by: openalex (`doi:10.1137/090760805`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's exact LETF-versus-index formula (leveraged return = multiple of index return minus a term proportional to realized variance) implies a tradable hedged spread: long the index ETF, short the 2x LETF with the matching notional, rebalanced weekly to harvest the variance drag. The 'dynamic replication' variant is just index exposure, so it is not used.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant target weights every weekly rebalance date: SPY 0.5, SSO -0.25, QQQ 0.5, QLD -0.25. Adjusted prices are used, so distributions are included in the returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review letf-decay-harvest-avellaneda-2010 --match yes` (or `--match no --note "..."`)

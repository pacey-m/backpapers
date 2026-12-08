# G10 Currency Carry (Crowded Carry Study) (`g10-crowded-carry-zamani-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Crowded Carry: Crash Risk in Currency and Crypto Markets † (Reza Zamani, Paraj Goyal, 2026). https://doi.org/10.2139/ssrn.7731319
- Found by: ssrn (`doi:10.2139/ssrn.7731319`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's main tradable strategy is a G10 currency carry trade, which needs only currency pairs and their interest-rate differentials, and the engine supports both. The crypto funding-rate carry needs perpetual-futures funding rates and the CFTC crowding signal needs positioning data, so neither is the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Engine conventions: the interest-rate difference for a pair is base rate minus quote rate. For USD_XXX pairs, a long position in currency XXX is a negative weight on the pair. At the first decision, rebalance immediately if rates are available. If a pair's rate difference is missing on a date, drop that currency from the ranking. If fewer than six currencies remain, use floor(n/3) currencies per leg, with each leg's weights summing to 0.5 in absolute value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review g10-crowded-carry-zamani-2026 --match yes` (or `--match no --note "..."`)

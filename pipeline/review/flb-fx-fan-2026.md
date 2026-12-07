# Forward-Liquidity Commonality Beta Currency Strategy (`flb-fx-fan-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Forward-Liquidity Commonality and Currency Risk Premia (Minyou Fan, Jiadong Liu, 2026). https://doi.org/10.2139/ssrn.7747438
- Found by: ssrn (`doi:10.2139/ssrn.7747438`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is each currency's sensitivity of its forward bid-ask spread to aggregate forward illiquidity. That needs bid and ask quotes on currency forwards, and the engine only has mid reference rates and interest-rate differentials, so no price-based proxy can reproduce it.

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
      `python -m pipeline review flb-fx-fan-2026 --match yes` (or `--match no --note "..."`)

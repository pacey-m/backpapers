# Sell on a Percentage of the Historical High (Trailing Stop) across Futures (`trailing-stop-high-xasset-xu-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Optimal stopping under probability distortion (Zuo Quan Xu, Xun Yu Zhou, 2013). https://doi.org/10.1214/11-aap838
- Found by: openalex (`doi:10.1214/11-aap838`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is theoretical, but it justifies the 'sell on a percentage of historical high' liquidation rule, which can be traded as a trailing-stop entry/exit rule on daily prices. The entry rule is our own assumption, filled in from standard practice.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Per-market state (flat/long) is derived from entry dates and prices supplied by the engine, or recomputed from the history window. The window is about 700 sessions, so recompute the state by replaying the rule over the window from the start. Skip any market with fewer than 101 sessions of history. Entry needs a close strictly above the prior 100 closes' maximum (use the cumulative return index, not raw price levels).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trailing-stop-high-xasset-xu-2013 --match yes` (or `--match no --note "..."`)

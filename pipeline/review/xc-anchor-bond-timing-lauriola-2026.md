# Cross-Country Anchor-Based Term-Premium Bond Timing (`xc-anchor-bond-timing-lauriola-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: The Macro Anchor as a Short-Rate Central Tendency: Bond Risk Premia and an Empirical-Design Decomposition (Saverio Lauriola, 2026). https://doi.org/10.2139/ssrn.7684104
- Found by: ssrn (`doi:10.2139/ssrn.7684104#cross-country-model-implied-term-premium-bond-timing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-country model-implied term-premium bond timing: Apply the same anchor-based residual (local 10-year yield minus a model pure-expectations yield) across nine developed government bond markets. Go long country bond ETFs whose residual is high, rebalanced monthly; this is limited by the availability of local yield series and country bond ETFs.
- Model: claude-opus-5-5
- Decision: not_replicable. The cross-country signal needs local 10-year government yields for nine developed markets, plus each country's neutral real rate and trend inflation as the model anchor. Yahoo offers only US Treasury yield indices and no macro series. Single-country government bond ETFs are also mostly unavailable or too young.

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
      `python -m pipeline review xc-anchor-bond-timing-lauriola-2026 --match yes` (or `--match no --note "..."`)

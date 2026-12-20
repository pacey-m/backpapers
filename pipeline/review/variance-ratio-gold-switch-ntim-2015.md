# Gold Variance-Ratio Momentum/Reversal Switch (`variance-ratio-gold-switch-ntim-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: On the efficiency of the global gold markets (Collins Gyakari Ntim, John English, Jacinta C. Nwachukwu, Yan Wang, 2015). https://doi.org/10.1016/j.irfa.2015.03.013
- Found by: openalex (`doi:10.1016/j.irfa.2015.03.013`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1057521915000642/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a variance-ratio efficiency test of gold prices, not a trading strategy. Its finding, that gold returns are predictable when the variance ratio departs from 1, can be turned into a simple regime-switching momentum/reversal rule on gold futures. This is a loose proxy, implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly rebalance; need at least 505 sessions of history, otherwise return weight 0. Use log returns of the back-adjusted series.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review variance-ratio-gold-switch-ntim-2015 --match yes` (or `--match no --note "..."`)

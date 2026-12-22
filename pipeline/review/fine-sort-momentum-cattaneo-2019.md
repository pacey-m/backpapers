# Fine-Grained 12-2 Momentum Sort (Extreme 2.5% Tails) (`fine-sort-momentum-cattaneo-2019`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Characteristic-Sorted Portfolios: Estimation and Inference (Matias D. Cattaneo, Richard K. Crump, Max H. Farrell, Ernst Schaumburg, 2019). https://doi.org/10.1162/rest_a_00883
- Found by: openalex (`doi:10.1162/rest_a_00883`); text used: open-access PDF (https://arxiv.org/pdf/1809.03584), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's momentum application (12-2 momentum sorted into many fine portfolios, long extreme winners and short extreme losers) can be computed from daily prices of point-in-time S&P 500 members. The paper's main point is a statistical method, but the momentum spread is a tradable rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decisions. Use closes at index -22 (21 sessions before the latest, i.e. iloc[-22]) and iloc[-253] (252 sessions before) to match the rules: mom = P[t-21]/P[t-252]-1. Drop columns with NaN in either price. Long k top and short k bottom with equal weights summing to +1 and -1. If fewer than 80 eligible stocks, return no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fine-sort-momentum-cattaneo-2019 --match yes` (or `--match no --note "..."`)

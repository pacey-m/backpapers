# Moving-Average Crossover Trend Following with Hysteresis Across Futures (`optimal-ma-crossover-costs-zakamulin-2022`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Optimal Trend-Following With Transaction Costs (Valeriy Zakamulin, Javier Giner, 2022). https://doi.org/10.1016/j.irfa.2023.102928
- Found by: openalex (`doi:10.1016/j.irfa.2023.102928`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says the optimal trend-following rule resembles a simple moving average crossover, which can be built from daily prices. Details are filled with standard choices (50/200-day SMA, long or flat). The paper's own test is on US stocks, so I apply the rule to a multi-asset futures set to get a different return profile.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use cumulative returns from the back-adjusted futures series to avoid level problems. If fewer than 200 sessions are available, hold zero. Keep per-market state across days; the weights are state/9.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review optimal-ma-crossover-costs-zakamulin-2022 --match yes` (or `--match no --note "..."`)

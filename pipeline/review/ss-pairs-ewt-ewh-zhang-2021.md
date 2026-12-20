# State-Space Filtered Spread Pairs Trading (EWT vs EWH) (`ss-pairs-ewt-ewh-zhang-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Pairs trading with general state space models (Zhang Guang, 2021). https://doi.org/10.1080/14697688.2021.1890806
- Found by: openalex (`doi:10.1080/14697688.2021.1890806`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a pairs-trading rule on a filtered mean-reverting spread, with EWT vs EWH as an example. I implement a simplified, standard version with a rolling log-spread z-score on that pair, since the state space model and Monte Carlo rule selection cannot be reproduced exactly.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.3184, annual vol: None
- Where: Abstract: 31.84% annualized return for the EWT-EWH pair with the paper's own approach (in-sample, not matched to our simplified rule).

## Notes from extraction to coding
Track the entry date and side for the time stop. Need 120 sessions of filtered spread before trading. Position sign: long-spread means long EWT/short EWH when z < -2. Exit on z >= 0 for long-spread, z <= 0 for short-spread.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ss-pairs-ewt-ewh-zhang-2021 --match yes` (or `--match no --note "..."`)

# Mean-Reversion Equity Premium Timing (SPY) (`premium-timing-meanrev-spy-michaelides-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Stock Market Mean Reversion and Portfolio Choice Over the Life Cycle (Alexander Michaelides, Yuxin Zhang, 2017). https://doi.org/10.1017/s0022109017000357
- Found by: openalex (`doi:10.1017/s0022109017000357`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes timing the equity share on a time-varying expected equity premium. A price-only mean-reversion proxy for that premium can be traded as a SPY/cash timing rule. The life-cycle and labor-income parts are dropped.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 500 closes; if fewer than 500 are available, hold no position. Weight is computed from the close on the decision date, and the engine executes at the next close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review premium-timing-meanrev-spy-michaelides-2017 --match yes` (or `--match no --note "..."`)

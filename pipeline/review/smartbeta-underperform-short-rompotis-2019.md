# Short Smart Beta ETFs Against the Market (`smartbeta-underperform-short-rompotis-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: A performance evaluation of smart beta exchange traded funds (Gerasimos Georgiou Rompotis, 2019). https://doi.org/10.1504/ijfmd.2019.104079
- Found by: openalex (`doi:10.1504/ijfmd.2019.104079`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper has no explicit trading rule, but its main finding (smart beta ETFs do not beat the market) gives a testable implementation: long the market, short an equal-weight basket of smart beta ETFs. This is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights: SPY +0.5; each of the seven short ETFs -0.5/7. Rebalance on the last session of each month. Shorts pay no borrow fee in the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review smartbeta-underperform-short-rompotis-2019 --match yes` (or `--match no --note "..."`)

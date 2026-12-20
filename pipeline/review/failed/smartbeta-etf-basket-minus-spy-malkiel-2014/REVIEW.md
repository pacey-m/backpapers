# Smart Beta ETF Basket Minus Cap-Weighted Market (`smartbeta-etf-basket-minus-spy-malkiel-2014`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: Is Smart Beta Really Smart? (Burton Gordon Malkiel, 2014). https://doi.org/10.3905/jpm.2014.40.5.127
- Found by: openalex (`doi:10.3905/jpm.2014.40.5.127`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a critique of smart beta. The testable claim is that smart beta ETFs do not reliably beat cap-weighted indexes, so I implemented a long smart-beta basket against short SPY spread from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
All long ETFs launched by mid-2013, so history is sufficient. Weights are constant, so the strategy simply rebalances monthly to +0.2 for each of the five ETFs and -1.0 for SPY.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review smartbeta-etf-basket-minus-spy-malkiel-2014 --match yes` (or `--match no --note "..."`)

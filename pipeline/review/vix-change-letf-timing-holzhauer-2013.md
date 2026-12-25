# VIX-Change Timing Between Leveraged Bull and Bear ETFs (`vix-change-letf-timing-holzhauer-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Bad news bears: Effects of expected market volatility on daily tracking error of leveraged bull and bear ETFs (Hunter Matthew Holzhauer, Xing Lu, Robert W. McLeod, Jamshid Mehran, 2013). https://doi.org/10.1108/mf-09-2012-0203
- Found by: openalex (`doi:10.1108/mf-09-2012-0203`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives only a contemporaneous regression link between VIX changes and leveraged ETF tracking error and no explicit timing rule. A simple daily VIX-change timing rule between a 2x bull and a 2x bear ETF is the closest tradable version, with low confidence.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights for ^VIX must be 0. Use the VIX close of the decision date versus the previous session. If the VIX change is NaN, return no position. Expect high turnover and heavy costs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-change-letf-timing-holzhauer-2013 --match yes` (or `--match no --note "..."`)

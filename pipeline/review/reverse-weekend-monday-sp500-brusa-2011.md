# Reverse Weekend Effect: Long S&P 500 Stocks on Mondays (`reverse-weekend-monday-sp500-brusa-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Reverse weekend effect, trading volume, and illiquidity (Jorge Brusa, Rodrigo Hernández, Pu Liu, 2011). https://doi.org/10.1108/03074351111153212
- Found by: openalex (`doi:10.1108/03074351111153212`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Monday (reverse weekend) effect in large individual stocks. This can be traded with daily closes of S&P 500 members by holding them only over the Monday session. Only the abstract is available, so the details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekday of the decision date: Thursday sets equal weights across current members, Friday sets all to zero, other days return no change. Use the previous-session shift for holidays. Skip any stock with missing prices at a Thursday decision.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review reverse-weekend-monday-sp500-brusa-2011 --match yes` (or `--match no --note "..."`)

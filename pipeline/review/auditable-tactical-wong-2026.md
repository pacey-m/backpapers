# State-Based Tactical Allocation with Fast De-Risking and Slow Re-Risking (`auditable-tactical-wong-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Auditable Tactical Allocation Systems: Preregistered Recursive Walk-Forward Protocol (WONG Ping Kuen, Wilson H.S. Tong, 2026). https://doi.org/10.17605/osf.io/79zuh
- Found by: openalex (`doi:10.17605/osf.io/79zuh`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a tactical allocation system built from observable market states, state-specific portfolios, de-risking and re-risking rules, and volatility and momentum controls, all of which can be computed from daily ETF prices. Only the abstract is available, so the specific parameters are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decision dates within the history are the last session present in each ISO week (the current date counts as its week's last session). The minimum-of-four-weeks rule is stateless, so no stored state is needed. The earliest of the four dates needs 20 + 504 - 1 volatility observations (about 540 sessions including the three-week offset), which fits in the 700-session window. If fewer than 504 volatility values are available, use those available, requiring at least 252; before that, hold 100% SHY. Return weights on every weekly call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review auditable-tactical-wong-2026 --match yes` (or `--match no --note "..."`)

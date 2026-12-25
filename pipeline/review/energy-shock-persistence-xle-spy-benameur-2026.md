# Energy Sector Shock Persistence (XLE minus SPY) (`energy-shock-persistence-xle-spy-benameur-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Shock to Remember: Dynamic Stock-Market Responses to Armed Conflict (Kameleddine B. Benameur, Yaacob Ibrahim, Jamal Ali Al‐Khasawneh, Ahmed Hassanein, 2026). https://doi.org/10.3390/ijfs14110302
- Found by: openalex (`doi:10.3390/ijfs14110302#energy-sector-shock-persistence`); text used: abstract only (no open full text)
- One of several strategies in this paper: Energy-sector shock persistence: Same abnormal-shock trigger applied to XLE minus SPY (5-day excess return beyond 2 sigma), trading the spread in the shock direction for 20 sessions, using the oil and gas sector from the paper.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes event-driven sector responses; the assigned variant is an implementable shock rule on the XLE-minus-SPY spread, which uses only daily ETF prices. Details come from the abstract and are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights sum to zero net (long 0.5/short 0.5). Need at least 255 sessions of history before the first signal. Track entry date to count 20 sessions; on non-signal days return no change. Count sessions held by using the entry date supplied by the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review energy-shock-persistence-xle-spy-benameur-2026 --match yes` (or `--match no --note "..."`)

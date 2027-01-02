# Same-Calendar-Month Anomaly Rotation (Long-Short) (`anomaly-month-rotation-keloharju-2016`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Return Seasonalities (Matti Keloharju, Juhani T. Linnainmaa, Peter Mikael Nyberg, 2016). https://doi.org/10.1111/jofi.12398
- Found by: openalex (`doi:10.1111/jofi.12398#same-calendar-month-anomaly-rotation`); text used: full text (https://www.nber.org/papers/w20815.pdf), read in memory, references and proofs removed (6,511 characters)
- One of several strategies in this paper: Same-Calendar-Month Anomaly Rotation: Each month, rank 15 long-short stock anomaly strategies on their average same-calendar-month return over the prior 20 years; go long the three best and short the three worst.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The rotation ranks 15 anomaly portfolios on up to 20 years of their own past same-month returns, and the engine cannot rebuild those portfolios point in time. It gives only each day's index members, prices from 2016 and at most six fiscal years of accounts.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review anomaly-month-rotation-keloharju-2016 --match yes` (or `--match no --note "..."`)

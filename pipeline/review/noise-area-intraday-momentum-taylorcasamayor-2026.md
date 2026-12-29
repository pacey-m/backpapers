# Noise-Band Intraday Momentum on Gold, Silver and Oil (`noise-area-intraday-momentum-taylorcasamayor-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Do Popular Day-Trading Strategies Work (Taylor-Casamayor, 2026). https://doi.org/10.5281/zenodo.25508780
- Found by: openalex (`doi:10.5281/zenodo.25508780#noise-band-intraday-momentum-on-commodities`); text used: full text (https://zenodo.org/records/25508781/files/Do%20Popular%20Day-Trading%20Strategies%20Work.pdf), read in memory, references and proofs removed (3,177 characters)
- One of several strategies in this paper: Noise-band intraday momentum on commodities: The same half-hourly noise-band breakout (20 sessions, 1.5 multiplier, fixed stop and target, flat at the close) on the GLD, SLV and USO ETFs, standing in for the gold, silver and crude oil markets the paper checked.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper says its noise-band momentum rule was also tested on gold, silver and crude oil, where it failed. The rule needs only intraday prices, so it can be tested unchanged on GLD, SLV and USO as proxies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data and costs; The rule does have some weak points); our own choice: The ETF proxies GLD, SLV and USO, and equal weights of one third.
- Rule 2: found in the paper (The one that survived: intraday momentum); our own choice: 5-minute bars and checking stops and targets every 5 minutes.
- Rule 3: found in the paper (The one that survived: intraday momentum); our own choice: Measuring the distance as a fraction of the opening price and excluding today.
- Rule 4: found in the paper (The one that survived: intraday momentum)
- Rule 5: found in the paper (The one that survived: intraday momentum); our own choice: Ignoring signals while a position is open.
- Rule 6: found in the paper (The one that survived: intraday momentum); our own choice: Re-entry only at a later entry time.
- Rule 7: found in the paper (The one that survived: intraday momentum); our own choice: Detecting stop and target hits from 5-minute highs and lows, measured from the fill price.
- Rule 8: found in the paper (The one that survived: intraday momentum); our own choice: Sending the exit one minute before the close.

## Notes from extraction to coding
Decision times: 10:00 to 15:55 every 5 minutes, plus "close-1". Entries are allowed only at minutes :00 and :30 from 10:00 to 15:30. The price at time t is the close of the last completed 5-minute bar ending at t, both today and on past sessions. The opening price is the open of the 09:30 bar. The previous close is the last bar close of the prior session. Trade an ETF only once 20 prior sessions with the needed bars exist. If a past session lacks a bar at t (for example a half day), use the most recent 20 sessions that have it. On early-close days, exit at close-1.

Stop and target use the engine's entry price (the fill). Long: exit if a low <= entry*(1-0.0017) or a high >= entry*(1+0.00255). Short: exit if a high >= entry*(1+0.0017) or a low <= entry*(1-0.00255). Only look at bars that start at or after the entry fill. Do not re-enter at the same decision at which a position was closed.

Count entries per ETF per day, resetting each session. Return "no change" when no position changes, so that open positions are not rebalanced. When one ETF changes, keep the others' positions as they are.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review noise-area-intraday-momentum-taylorcasamayor-2026 --match yes` (or `--match no --note "..."`)

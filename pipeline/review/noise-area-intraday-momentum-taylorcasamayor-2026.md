# Nasdaq Noise-Band Intraday Momentum with Fixed Stop and Target (`noise-area-intraday-momentum-taylorcasamayor-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Do Popular Day-Trading Strategies Work (Taylor-Casamayor, 2026). https://doi.org/10.5281/zenodo.25508780
- Found by: openalex (`doi:10.5281/zenodo.25508780`); text used: full text (https://zenodo.org/records/25508781/files/Do%20Popular%20Day-Trading%20Strategies%20Work.pdf), read in memory, references and proofs removed (3,177 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's one surviving strategy, an intraday noise-band breakout on Nasdaq futures with a fixed stop and target, needs only 1-minute prices. It can be tested on QQQ, because the engine has no intraday futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data and costs); our own choice: QQQ as the instrument and minute-by-minute evaluation
- Rule 2: found in the paper (The one that survived: intraday momentum); our own choice: absolute percentage move, and the definitions of the price at T and the open
- Rule 3: found in the paper (The one that survived: intraday momentum); our own choice: band applied multiplicatively as a percentage
- Rule 4: found in the paper (The one that survived: intraday momentum)
- Rule 5: found in the paper (Data and costs); our own choice: 100% of NAV per trade and one position at a time
- Rule 6: found in the paper (The one that survived: intraday momentum); our own choice: levels measured from the fill price, touch detection on 1-minute bars, and re-entry after an exit
- Rule 7: found in the paper (The one that survived: intraday momentum)
- Rule 8: found in the paper (The one that survived: intraday momentum); our own choice: decision one minute before the close

## Notes from extraction to coding
Use 1-minute bars with a decision at every minute from 10:00 to close-1 (each full minute, plus 'close-1'). Entries are evaluated only on the half-hour times; stop and target checks and the final flatten happen at any minute.

Do not trade until 20 prior sessions are available. On early-close days, skip check times at or after the close, and flatten at close-1. For a time T that some prior sessions lack (early closes), average over the last 20 sessions that have a bar at T. If a bar is missing at T, use the last bar at or before T.

The previous close is the last regular-session price of the prior session. Because prices are adjusted, make sure the previous close and today's open are on the same adjustment basis (ex-dividend days).

The entry price is the engine's fill price, one minute after the signal. Only check stop and target on bars after the fill bar. For a long, stop if low <= entry x (1 - 0.0017) and target if high >= entry x (1 + 0.00255). Mirror this for a short.

Return 'no change' while holding and no exit is triggered. Count entries per session and reset the count each day. Do not open a new position on the same decision that closes one.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review noise-area-intraday-momentum-taylorcasamayor-2026 --match yes` (or `--match no --note "..."`)

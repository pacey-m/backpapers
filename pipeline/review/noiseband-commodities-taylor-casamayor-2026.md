# Gold, Silver and Oil Noise-Band Intraday Momentum (`noiseband-commodities-taylor-casamayor-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Do Popular Day-Trading Strategies Work (Taylor-Casamayor, 2026). https://doi.org/10.5281/zenodo.25508780
- Found by: openalex (`doi:10.5281/zenodo.25508780#noise-band-intraday-momentum-on-commodities`); text used: full text (https://zenodo.org/records/25508781/files/Do%20Popular%20Day-Trading%20Strategies%20Work.pdf), read in memory, references and proofs removed (3,177 characters)
- One of several strategies in this paper: Noise-band intraday momentum on commodities: The same half-hourly noise-band breakout (20 sessions, 1.5 multiplier, fixed stop and target, flat at the close) on the GLD, SLV and USO ETFs, standing in for the gold, silver and crude oil markets the paper checked.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The author states the noise-band rule and says it was tested on gold, silver and crude oil and failed, but gives no commodity-specific settings or figures, so this is a loose copy carrying the Nasdaq settings over. A QQQ version would duplicate the Nasdaq entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 'The one that survived: intraday momentum', weak points paragraph); our own choice: ETF stand-ins and the one-third weight per ETF
- Rule 2: found in the paper (Section 'Data and costs', data table, main tests row); our own choice: the paper states these hours for Nasdaq only; using them for commodities
- Rule 3: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: today excluded from the 20 sessions
- Rule 4: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: width applied as a percentage of the starting level
- Rule 5: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: one position per ETF at a time, no reversal
- Rule 6: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: same percentage on commodities, trigger on 1-minute high and low, fill one minute later, no re-entry at the exit time
- Rule 7: found in the paper (Section 'The one that survived: intraday momentum'); our own choice: exit decided one minute before the close; the limit counted per ETF

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules use 5-minute bars, and check stops and targets only on 5-minute closes, calling both our choice. The paper uses 1-minute bars, including for gold, silver and oil, and models fills from them. With such tight exits this changes trades. Use 1-minute bars and trigger stop and target on each one. (the paper: "from 1-minute bars so they were not real executions either.")

## Notes from extraction to coding
Use 1-minute bars. Decision times: every minute from 10:00 up to "close-2", plus "close-1" (generate the list in code). New entries only at :00 and :30 from 10:00 to 15:30. The price and bars at a decision time are only those completed by then.
On half days (13:00 close) there are no checks after the close, and "close-1" flattens everything.
sigma(t) needs 20 prior sessions with an open and a price at t. If a bar is missing, use the last completed bar of that day. If a prior session was a half day and has no bar at t, skip it and use the 20 most recent sessions that do. If fewer than 20 are available, do not trade that ETF.
Stop and target are measured from the engine's recorded entry price (the fill). Long: exit if low <= entry x (1 - 0.0017) or high >= entry x (1 + 0.00255). Short: exit if high >= entry x (1 + 0.0017) or low <= entry x (1 - 0.00255). Only test bars that start at or after the entry fill, never bars from before the position existed. Test every such bar not yet tested, so that a missing decision time cannot skip a touch.
Keep a per-ETF count of entries, reset each day, with a maximum of 4.
Return "no change" when no ETF enters or exits. When one ETF changes, try not to resize the others for weight drift: keep their targets at the same +1/3, -1/3 or 0.
Yesterday's close must be on the same split-adjusted basis as today's open (USO had a 1-for-8 reverse split in April 2020, which would otherwise create a false gap).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review noiseband-commodities-taylor-casamayor-2026 --match yes` (or `--match no --note "..."`)

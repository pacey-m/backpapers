# Liquidity Sweep, FVG Inversion and Trendline Break on 15-Minute QQQ and SPY (`sweep-ifvg-trendline-qqq-syed-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Sweep → IFVG → Trendline Break: A Refined Three-Confirmation Intraday Strategy - Definition and Multi-Timeframe Evaluation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24442588
- Found by: openalex (`doi:10.5281/zenodo.24442588`); text used: full text (https://zenodo.org/records/24442589/files/Syed_Sweep_IFVG_Trendline_Break_Research_Paper.pdf), read in memory, references and proofs removed (1,440 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The full paper defines the signal precisely from price bars, so it can be run intraday on QQQ and SPY, the closest proxies for its two markets (NAS100 and S&P 500). Regular-hours data loses the London killzone and the overnight session levels, so the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 8, Conclusion); our own choice: Regular-hours bars joined across sessions; QQQ and SPY as proxies.
- Rule 2: found in the paper (Section 2, Strategy Definition)
- Rule 3: found in the paper (Section 2.1, Liquidity levels); our own choice: Strict inequality for ties.
- Rule 4: found in the paper (Section 2.1, Liquidity levels); our own choice: Asia and London levels omitted for lack of data; previous day is the regular session.
- Rule 5: found in the paper (Section 2.1, Liquidity levels); our own choice: From which bar onward a level can be used up.
- Rule 6: found in the paper (Section 2.2, Step 1); our own choice: Confirmations reset on a deeper sweep.
- Rule 7: found in the paper (Section 2.2, Step 1)
- Rule 8: found in the paper (Section 2.3, Step 2)
- Rule 9: found in the paper (Section 2.3, Step 2); our own choice: The sweep bar itself can confirm.
- Rule 10: found in the paper (Section 2.4, Step 3)
- Rule 11: found in the paper (Section 2.5, The signal); our own choice: Window limited to regular hours; signals outside it end the setup.
- Rule 12: found in the paper (Abstract)
- Rule 13: found in the paper (Section 3.3, Simulation); our own choice: Checks at 15-minute closes only, forced by the engine.
- Rule 14: found in the paper (Section 3.3, Simulation)
- Rule 15: found in the paper (Section 6, Risk and Position Sizing); our own choice: Upper value of 0.5% and the 100% cap per ETF.
- Rule 16: our own choice: One position per ETF and no trade on conflicting signals.

## Notes from extraction to coding
Use 15-minute bars. Call times: 09:45, then every 15 minutes to 15:45, plus "close". Entries are allowed only at 09:45-11:00, exits at all call times.

Setup state must be built from all bars, including afternoon bars. At each call, either update state incrementally over every new bar or replay a sufficiently long trailing window (at least several hundred bars) from scratch, so that the result is deterministic.

Order of processing per bar t: (1) confirm the pivot at t-5; (2) detect sweeps against levels that were unused before bar t, then mark every level that bar t trades beyond as used; (3) cancel setups (close beyond the sweep extreme, or t - s > 30); (4) record a new gap formed at t; (5) check inversion and trendline break; (6) if both flags are set, emit the signal if the bar is in the window, and end the setup.

A level set by a pivot is already used if any bar after the pivot bar traded beyond it. This matters for the equal-lows level.

Store S, T, side and weight per ticker when the entry is ordered. Return the same weight for the open position, or 'no change', so it is not resized. When one ETF changes, keep the other's weight unchanged.

Skip a signal if E - S <= 0 (mirror for shorts). Half-day sessions simply have fewer bars.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sweep-ifvg-trendline-qqq-syed-2026 --match yes` (or `--match no --note "..."`)

# Weekly ADX and Parabolic SAR Trend System on USD Currency Pairs (`adx-sar-fx-gurrib-2018`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Performance of the Average Directional Index as a market timing tool for the most actively traded USD based currency pairs (Ikhlaas Gurrib, 2018). https://doi.org/10.21511/bbs.13(3).2018.06
- Found by: openalex (`doi:10.21511/bbs.13(3).2018.06`); text used: full text (https://web.archive.org/web/2id_/https://www.businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/10757/BBS_2018_03_Gurrib.pdf), read in memory, references and proofs removed (7,684 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's ADX and Parabolic SAR system on USD currency pairs can be tested on daily G10 rates, with weekly highs and lows built from daily closes. The library so far holds only a futures version that leaves out currencies, so this entry is the paper's own market with the authors' buy-then-sell trade pairing.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 58); our own choice: Equal weight of one sixth per pair; CNY left out.
- Rule 2: found in the paper (Section 2 Data, p. 61); our own choice: Weekly high and low taken from daily closes.
- Rule 3: found in the paper (Section 3, p. 62)
- Rule 4: found in the paper (Section 3, p. 63, equation (7))
- Rule 5: found in the paper (Section 3, p. 63, equation (8))
- Rule 6: found in the paper (Section 3, p. 63); our own choice: Parabolic SAR acceleration settings.
- Rule 7: found in the paper (Section 3, p. 63); our own choice: No same-week reversal and a flat start, inferred from trade counts and the Swiss franc example.

## Notes from extraction to coding
Recompute the indicators on every call from all weekly bars in the history window. Group by calendar week (Monday to Friday), and drop the first week of the window if it may be partial. The decision date is the last session of its week, so the current bar is complete.

Act only on the signal of the current week. Take the current state of each pair (long, short or flat) from the sign of the held position; do not replay past signals. Return target weights for all six pairs every time: sign x 1/6 for open positions and 0 for flat ones.

Parabolic SAR: use Wilder's standard recursion on the weekly high and low. Initialise the trend as long if the second bar's close is at or above the first's, otherwise short, with SAR at the first bar's low (long) or high (short) and the extreme point at the opposite end. In an uptrend, the SAR may not exceed the lows of the previous two bars (mirrored in a downtrend). On a flip, set SAR to the previous extreme point and reset the acceleration to 0.02. Compare the current close with the SAR value in force for the current bar, after any flip.

If DI+ + DI- is 0, set DX to 0. If a pair lacks enough bars for ADX (about 29 weeks), give it no signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adx-sar-fx-gurrib-2018 --match yes` (or `--match no --note "..."`)

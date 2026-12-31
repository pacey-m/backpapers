# Weekly ADX and Parabolic SAR Trend System on Cross-Asset Futures (`adx-sar-futures-gurrib-2018`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Performance of the Average Directional Index as a market timing tool for the most actively traded USD based currency pairs (Ikhlaas Gurrib, 2018). https://doi.org/10.21511/bbs.13(3).2018.06
- Found by: openalex (`doi:10.21511/bbs.13(3).2018.06#adx-and-parabolic-sar-on-cross-asset-futures`); text used: full text (https://web.archive.org/web/2id_/https://www.businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/10757/BBS_2018_03_Gurrib.pdf), read in memory, references and proofs removed (7,684 characters)
- One of several strategies in this paper: ADX and Parabolic SAR on cross-asset futures: The same weekly ADX(14) > 25 entry and Parabolic SAR exit, long and short in equal slices, applied to non-currency futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F and LE=F. Weekly highs and lows are built from daily settlement prices.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests its weekly ADX and Parabolic SAR rule only on USD currency pairs, but applying that rule unchanged to other markets is explicitly allowed for this entry, and it needs only prices. The currency-pair version is already a separate entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The 12 futures markets and the equal 1/12 slices
- Rule 2: found in the paper (Section 2, Data, p. 61); our own choice: Weekly high and low taken from daily settlement prices; decision on the last session of the week
- Rule 3: found in the paper (Section 3, Research methodology, p. 62)
- Rule 4: found in the paper (Section 3, p. 63, equation (7))
- Rule 5: found in the paper (Section 3, p. 63); our own choice: Acceleration step 0.02 and maximum 0.20
- Rule 6: found in the paper (Section 3, p. 63, equation (8) and following text)
- Rule 7: found in the paper (Section 3, p. 63); our own choice: An opposite signal closes without reversing
- Rule 8: found in the paper (Section 3, p. 63); our own choice: Uninvested capital held as cash

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry trades equity-index, Treasury, energy, metal, grain and livestock futures. The paper never tests these; its system is applied only to seven USD currency pairs, so this cross-asset strategy is not in the paper. Replace it with the weekly rule on the available USD currency pairs, or drop the entry. (the paper: "tested onto the most actively traded USD based foreign currency pairs")

## Notes from extraction to coding
Group daily settlements by calendar week (holiday weeks are shorter but still count as one bar). Recompute the indicators from the whole available window on every call. Position state: on later calls, take each market's state from the sign of its current holding and apply only the latest week's signal. On the first call only, initialise the state by replaying the state machine from flat over all weekly bars in the window. Do not replay on every call, because a rolling start point could change how signals pair up. If no market changes state, return 'no change'. Otherwise return sign * 1/12 for all 12 markets. Parabolic SAR initialisation: the trend is up if the second weekly close is at least the first. The SAR starts at the first week's low (up) or high (down), and the extreme point at the corresponding high or low. Limit the SAR so it does not go inside the prior two weeks' lows (uptrend) or highs (downtrend). Reverse when the week's low or high crosses it, setting SAR to the previous extreme point and resetting the acceleration factor. If +DI + -DI = 0, set DX = 0. If the smoothed true range is 0, or there are too few bars for ADX (about 29 weeks), give no signal. A market with missing data is flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adx-sar-futures-gurrib-2018 --match yes` (or `--match no --note "..."`)

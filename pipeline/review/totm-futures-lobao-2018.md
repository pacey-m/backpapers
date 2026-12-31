# Turn-of-the-Month Effect on Bond, Commodity and Currency Futures (`totm-futures-lobao-2018`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Are African Stock Markets Inefficient? New Evidence on Seasonal Anomalies (Júlio Lob�ão, 2018). https://doi.org/10.2478/saeb-2018-0023
- Found by: openalex (`doi:10.2478/saeb-2018-0023#turn-of-the-month-on-non-equity-futures`); text used: full text (https://saeb.feaa.uaic.ro/index.php/saeb/article/download/1095/126), read in memory, references and proofs removed (9,635 characters)
- One of several strategies in this paper: Turn-of-the-month on non-equity futures: Apply the same four-session window (last session of the month and first three of the next), long only and otherwise flat, in equal weights to ZN=F, ZB=F, GC=F, CL=F, HG=F, ZC=F, 6E=F and 6J=F, deciding daily. This is our extension of the paper's equity rule to other asset classes.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's turn-of-the-month window (the last trading day of a month and the first three of the next) can be applied unchanged to futures using daily prices, which this task counts as the authors' rule on another market. The author tested it only on six African stock indices and has no bond, commodity or currency test of his own.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The eight futures markets; the paper studies only six African stock indices and has no futures, bond, commodity or currency test.
- Rule 2: found in the paper (Section 3, Turn-of-the-month effect, p. 291); our own choice: Use of the NYSE session calendar.
- Rule 3: found in the paper (Section 4, discussion of Table 10); our own choice: Order timing needed to capture the window under next-close execution.
- Rule 4: our own choice: Equal weights, 100% gross notional, no resizing within the window.
- Rule 5: found in the paper (Section 4, Table 10 description, p. 295); our own choice: Being flat rather than short outside the window.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry trades Treasury, commodity and currency futures. The paper tests turn-of-the-month only on six African stock indices and has no bond, commodity or currency strategy, so this is not a side strategy of the paper. Remove it, or keep the four-session rule on close equity instruments only. The window and fill timing themselves match.

## Notes from extraction to coding
Timing: let L be the last session of a month and N1, N2, N3 the first three sessions of the next. Non-zero targets apply to decision dates L-2, L-1, L and N1, and zero targets from N2 through L-3. Set +0.125 per market on L-2, return 'no change' on L-1, L and N1, set all to zero on N2, and return 'no change' or zeros otherwise.

The position of a decision date within the month must not use future price rows. Build the scheduled NYSE calendar deterministically with pandas: weekdays minus these holidays:
- New Year's Day (moved to Monday if on a Sunday, not observed if on a Saturday)
- Martin Luther King Day
- Presidents' Day
- Good Friday
- Memorial Day
- Juneteenth (from 2022, with weekend observance)
- Independence Day (with weekend observance)
- Labor Day
- Thanksgiving
- Christmas (with weekend observance)

Unscheduled closures need no special handling. If a market has no price on the entry date, give it zero weight for that window and do not redistribute its weight. If the first decision of the backtest falls inside a window (L-1, L or N1) with no position held, it is fine to enter then.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review totm-futures-lobao-2018 --match yes` (or `--match no --note "..."`)

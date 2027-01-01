# Bullish Moving-Average Ribbon, Next-Session Open to Close (`ma-ribbon-zhang-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Testing the Premises Behind Popular Technical-Analysis Scripts under Pre-Registration (Henry Zhang, 2026). https://arxiv.org/abs/2612.02302
- Found by: arxiv (`arxiv:2612.02302#moving-average-ribbon`); text used: full text (https://arxiv.org/html/2612.02302), read in memory, references and proofs removed (1,638 characters)
- One of several strategies in this paper: Moving-average ribbon: Daily, go long any name whose close is above its 5-day average, whose 5-day average is above its 20-day average, and whose close is above its 60-day average. The control rule is close above the 20-day average. Same 12-name universe, one-session holds.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states premise P3 in full (three moving-average conditions, decided at the close and paid on the next session's open-to-close return) and reports its result. Our data can reproduce this on 11 of the 12 names; IBIT's history starts too late for the engine.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Universe, data and splits); our own choice: IBIT is dropped because its history starts in 2024, too late for the engine.
- Rule 2: found in the paper (Section 2, The premises tested)
- Rule 3: found in the paper (Section 2.1, P3: Moving-average ribbon); our own choice: Simple (not exponential) moving averages.
- Rule 4: found in the paper (Section 2, The premises tested)
- Rule 5: found in the paper (Section 3.3, The gate battery); our own choice: Investing 100% of NAV across the qualifying names and holding cash when none qualify.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules drop IBIT, leaving 11 names. The paper's universe has 12 including IBIT (Section 3.1); only discovery lacks it for want of data. IBIT is an available US ETF, so include it from when it has enough history (60 sessions for the longest average). (the paper: "IBIT has no data before 2024, so discovery effectively holds eleven names")

## Notes from extraction to coding
Use decision times "close-1" and "close". At "close-1" return zero weights for all names, so the exit fills at the close. At "close" compute the signal including today's close and return the equal weights, which fill at the next session's open. Never let the "close-1" call use or act on a new signal. Use split- and dividend-adjusted daily closes (one bar per day is enough). A name needs 60 closes to be eligible; otherwise it does not qualify. Early-close sessions follow the same "close-1" and "close" logic. META traded as FB before June 2022; make sure its earlier history is included. Do not add IBIT.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-ribbon-zhang-2026 --match yes` (or `--match no --note "..."`)

# Daylight Switching Between an Eastern European Market and US Equities (`sad-daylight-season-murgea-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Seasonal affective disorder and the Romanian stock market (Aurora Murgea, 2016). https://doi.org/10.1080/1331677x.2016.1164924
- Found by: openalex (`doi:10.1080/1331677x.2016.1164924`); text used: full text (https://hrcak.srce.hr/file/253375), read in memory, references and proofs removed (16,262 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper suggests a calendar switch between the Romanian market and another market according to whether days are getting longer or shorter, which needs only dates and daily prices. The earlier entry had the direction and market wrong: in Romania the authors find higher returns as daylight shrinks, and they propose switching markets rather than shorting US equities.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, p. 185); our own choice: Fixed solstice dates of 21 June and 21 December
- Rule 2: found in the paper (Section 5, p. 185); our own choice: EPOL as the proxy for the Romanian market
- Rule 3: found in the paper (Section 5, p. 185); our own choice: SPY as the other market
- Rule 4: found in the paper (Section 5, p. 185); our own choice: No other filters or trades

## Notes from extraction to coding
The season depends only on the decision date's month and day: shortening if (month, day) >= (6, 21) and (month, day) <= (12, 20), otherwise lengthening. Return 'no change' when the current position already matches the target. On the first decision, enter the position for the current season. EPOL and SPY weights are 0 or 1 and never negative.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sad-daylight-season-murgea-2016 --match yes` (or `--match no --note "..."`)

# Ashura Window Long in Emerging Markets (EEM) (`ashura-window-eem-aqil-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: IMPACT OF ISLAMIC CALENDAR ANOMALIES ON STOCK RETURN: A COMPARATIVE STUDY OF SELECTED COUNTRIES (2000-2026) (Muhammad Aqil, Muhammad Asad Ali, Ibrar Ali Memon, 2026). https://doi.org/10.68156/qypqaf33
- Found by: openalex (`doi:10.68156/qypqaf33#ashura-window-long-on-emerging-markets`); text used: full text (https://iijhmss.com/IIJHMSS/index.php/IIJHMSS/article/download/497/518), read in memory, references and proofs removed (11,845 characters)
- One of several strategies in this paper: Ashura window long on emerging markets: Long EEM during 1-10 Muharram (tabular Hijri calendar) and in cash otherwise, as a proxy for the paper's KSE-100 Ashura effect. Daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines an Ashura window (1-10 Muharram) and reports positive returns in it for Pakistan's KSE-100, which is a calendar rule that daily prices can test. Pakistan's index is not in our data, so the authors' window is applied to a broad emerging-market ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Methodology, pp. 340-341); our own choice: Fixed +1 day offset for Pakistan and the listed dates
- Rule 2: found in the paper (Section 3, Methodology, p. 341); our own choice: Long position, EEM as the instrument, and the execution timing
- Rule 3: found in the paper (Section 3.2, p. 341); our own choice: Holding cash outside the window

## Notes from extraction to coding
Hard-code the 1 Muharram dates from rule 1. A window is [start, start + 9 calendar days]. For years after 2032, use the tabular civil Islamic calendar: the Julian day number of 1 Muharram of year H is 1948440 + 354*(H-1) + floor((3 + 11*H)/30).

To find the second NYSE session after d without looking at future prices, step forward over weekdays and skip the scheduled NYSE holidays computed by rule: New Year's Day, MLK Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with the usual weekend observance. Juneteenth, Independence Day, Labor Day, Memorial Day and Good Friday can fall in or next to a window.

Return an explicit weight on every date (1.0 or 0.0). No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ashura-window-eem-aqil-2026 --match yes` (or `--match no --note "..."`)

# Friday Effect from the Tunisian Stock Market (Africa Equity Proxy) (`friday-effect-spy-bouteska-2017`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Financial market anomalies: evidence from Tunisia stock market (Ahmed Bouteska, Boutheina Regaieg, 2017). https://doi.org/10.18488/journal.1007/2017.7.9/1007.9.238.250
- Found by: openalex (`doi:10.18488/journal.1007/2017.7.9/1007.9.238.250`); text used: full text (https://archive.aessweb.com/index.php/5004/article/download/3990/6277), read in memory, references and proofs removed (6,613 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's strongest and most emphasised calendar result, positive returns on Fridays, can be tested with daily closes on an ETF proxy. The authors study only Tunisia's TUNINDEX, which our data does not hold, so the earlier US-index version was on the wrong market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1 Data, p. 242); our own choice: AFK as proxy for TUNINDEX; long or cash, no shorting
- Rule 2: found in the paper (Section 4.4.2, p. 248); our own choice: Turning the finding into a long-only, Friday-only holding with cash otherwise
- Rule 3: found in the paper (Section 3 Methodology, p. 242); our own choice: Order timing and use of the NYSE calendar
- Rule 4: our own choice: Holiday handling

## Notes from extraction to coding
Compute NYSE holidays deterministically from the date; do not infer them from future prices.

Regular holidays:
- New Year's Day: 1 Jan. If it falls on a Sunday, observe Monday 2 Jan. If it falls on a Saturday, there is no closure.
- Martin Luther King Day: third Monday of January.
- Washington's Birthday: third Monday of February.
- Good Friday: two days before Easter Sunday (use the Gregorian computus).
- Memorial Day: last Monday of May.
- Juneteenth: 19 June, from 2022.
- Independence Day: 4 July.
- Labor Day: first Monday of September.
- Thanksgiving: fourth Thursday of November.
- Christmas: 25 December.

For Juneteenth, 4 July and Christmas, a Saturday holiday is observed on Friday and a Sunday holiday on Monday.

Also treat the one-off closures 2018-12-05 and 2025-01-09 as holidays (both were announced in advance).

The next sessions after t are the next weekdays that are not holidays. The function returns an explicit weight (1.0 or 0.0) every day, and needs no price history beyond a valid current price for AFK.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review friday-effect-spy-bouteska-2017 --match yes` (or `--match no --note "..."`)

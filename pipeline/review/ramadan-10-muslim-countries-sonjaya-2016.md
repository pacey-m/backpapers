# Ramadan Effect in the Kuwaiti Stock Market (`ramadan-10-muslim-countries-sonjaya-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: The Ramadan effect: Illusion or reality? (Azwar Ramadhana Sonjaya, Imam Wahyudi, 2016). https://doi.org/10.1016/j.aebj.2016.03.001
- Found by: openalex (`doi:10.1016/j.aebj.2016.03.001`); text used: full text (https://www.econstor.eu/bitstream/10419/187531/1/S2214462515300785-main.pdf), read in memory, references and proofs removed (8,656 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors point investors to buying during Ramadan in Kuwait, Oman and Tunisia, which needs only a calendar and daily prices. Kuwait has a US-listed ETF (KWT) with prices since 2020, enough for a test of more than three years.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction); our own choice: 100% of NAV in Kuwait; Oman and Tunisia are dropped for lack of an ETF.
- Rule 2: found in the paper (Section 3.1, Data); our own choice: A Saudi Umm al-Qura date table instead of the country's official dates.
- Rule 3: found in the paper (Section 4.2.2, end); our own choice: Fill at the close of the last session before 1 Ramadan.
- Rule 4: found in the paper (Section 4.2.2, end); our own choice: Exit at the last close before Eid rather than after it.
- Rule 5: found in the paper (Section 1, Introduction); our own choice: Holding cash outside Ramadan.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade EIDO, EWM, QAT and KSA with no selection, and drop Kuwait. The paper directs investors to exploit the effect only in Kuwait, Oman and Tunisia; Saudi Arabia never showed it. The basket should be the computable recommended market, Kuwait (KWT), despite its shorter history, without KSA, EIDO or EWM. (the paper: "exploit the abnormal stock returns in some Muslim countries (Kuwait, Oman and Tunisia)")

## Notes from extraction to coding
Hard-code the date table from rule 2. A session date s is in Ramadan if start <= s < eid.

The 'second NYSE session after t' must be computed from the calendar, not from future data. Step forward over weekdays, skipping these NYSE holidays: New Year's Day (observed Monday if it falls on Sunday; none if Saturday), Martin Luther King Day (3rd Monday of January), Presidents' Day (3rd Monday of February), Good Friday (Easter computed arithmetically), Memorial Day (last Monday of May), Juneteenth (June 19 from 2022, observed Friday or Monday), Independence Day (July 4, observed Friday or Monday), Labor Day (1st Monday of September), Thanksgiving (4th Thursday of November) and Christmas (December 25, observed Friday or Monday). One-off closures can be ignored.

Use the known position to decide whether KWT is held. If the first decision date already falls inside a Ramadan window, buy then. If KWT has no price on the decision date, make no purchase.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ramadan-10-muslim-countries-sonjaya-2016 --match yes` (or `--match no --note "..."`)

# Day-of-the-Week Effect in Developed Country Stock Markets (`dow-friday-monday-developed-etfs-cinko-2015`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Analyzing the Existence of the Day of the Week Effect in Selected Developed Country Stock Exchanges (Murat Çinko, Emin Avcı, Aslı Aybars, Mehtap Öner, 2015). https://doi.org/10.5539/ijef.v7n5p96
- Found by: openalex (`doi:10.5539/ijef.v7n5p96`); text used: full text (https://ccsenet.org/journal/index.php/ijef/article/download/45073/25843), read in memory, references and proofs removed (10,772 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports which weekdays had significant returns in which national stock indices, and these calendar positions can be traded with daily prices of country ETFs. The paper defines no portfolio itself, so the sizing and the translation into positions are ours.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, p. 101); our own choice: ETF proxies, one ETF per country, and keeping only countries with a significant coefficient (10% level included, as in Table 3)
- Rule 2: found in the paper (Section 3, p. 101); our own choice: Holding positions over the close-to-close interval with days and signs fixed from the paper's sample
- Rule 3: found in the paper (Section 4, p. 102); our own choice: Taking a short position on a significantly negative day
- Rule 4: found in the paper (Section 4, p. 102); our own choice: Taking a short position on a significantly negative day
- Rule 5: found in the paper (Section 4, p. 102); our own choice: Taking a long position on a significantly positive day
- Rule 6: found in the paper (Section 4, p. 103); our own choice: Taking a long position on a significantly positive day
- Rule 7: found in the paper (Section 4, p. 103); our own choice: Staying flat on Tuesday
- Rule 8: our own choice: The whole sizing rule: equal fixed 12.5% slice per country
- Rule 9: our own choice: The whole execution timing and the NYSE calendar

## Notes from extraction to coding
Compute NYSE holidays deterministically by rule: New Year's Day (a Sunday holiday moves to Monday; a Saturday one is not observed), Martin Luther King Day (3rd Monday of January), Washington's Birthday (3rd Monday of February), Good Friday (from the Easter computus), Memorial Day (last Monday of May), Juneteenth (June 19, from 2022), Independence Day (July 4), Labor Day (1st Monday of September), Thanksgiving (4th Thursday of November) and Christmas (December 25). For Juneteenth, July 4 and Christmas, a Saturday holiday is observed on Friday and a Sunday one on Monday. Do not try to predict one-off closures such as 2018-12-05 or 2025-01-09.

Let t be the last date in the history. Step forward two sessions on this calendar and use that date's weekday to pick the weights. Return the full target every session, with zeros for inactive ETFs; on Tuesday targets everything is zero. No lookback is needed. Never use later rows of data to find the next session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dow-friday-monday-developed-etfs-cinko-2015 --match yes` (or `--match no --note "..."`)

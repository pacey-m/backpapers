# Ramadan Holding Window on Indonesian Stocks (`ramadan-eido-fnb-arifin-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: The Dynamics of Indonesian Food and Beverage Sector Stocks during Holy Month of Ramadan using Markov Switch Approach (Salahuddin Rijal Arifin, Rizky Atika Salsabila Ivabianca Putri, Vanya Pinkan Maridelana, Elisabeth Fransiska Sibarani, Tria Putri Noviasari, 2026). https://doi.org/10.63922/ijbqr.v4i04.8443
- Found by: openalex (`doi:10.63922/ijbqr.v4i04.8443`); text used: full text (https://e-journal.citakonsultindo.or.id/index.php/IJBQR/article/download/8443/6303), read in memory, references and proofs removed (9,298 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a named calendar effect with a clear trigger (Ramadan) and states its expected direction (prices rise), so it can be tested with daily prices even though the authors define no trading rule and find no significant effect. The broad Indonesia ETF is only a loose proxy for their food and beverage stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 1140); our own choice: EIDO as the proxy instrument
- Rule 2: found in the paper (Method, Types and Sources of Data, pp. 1145-1146); our own choice: Window ends on the day before Eid al-Fitr
- Rule 3: found in the paper (Introduction, p. 1141); our own choice: Trading the effect at all, full weight of 100% of NAV and the order timing
- Rule 4: found in the paper (Literature Review, Market Anomaly, p. 1143); our own choice: Holding cash outside Ramadan

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry goes long during Ramadan and holds cash otherwise, but the paper has no trading strategy. It only runs a Markov-switching test of Ramadan on food and beverage returns, finds no significant effect and accepts the null. The long direction and timing rule are invented, so the entry should be dropped as containing no strategy.

## Notes from extraction to coding
Hard-code (first day of Ramadan, Eid al-Fitr day); the holding window is first <= d < eid.
2017-05-27, 2017-06-25
2018-05-17, 2018-06-15
2019-05-06, 2019-06-05
2020-04-24, 2020-05-24
2021-04-13, 2021-05-13
2022-04-03, 2022-05-02
2023-03-23, 2023-04-22
2024-03-12, 2024-04-10
2025-03-01, 2025-03-31
2026-02-19, 2026-03-21
Estimates for later years:
2027-02-08, 2027-03-10
2028-01-28, 2028-02-27
2029-01-16, 2029-02-15
2030-01-06, 2030-02-05
2030-12-26, 2031-01-25
2031-12-15, 2032-01-14
2032-12-04, 2033-01-03
2033-11-23, 2033-12-23
2034-11-12, 2034-12-12
2035-11-01, 2035-12-01
On decision date t, compute u = the second Monday-to-Friday day after t (for example np.busday_offset(t, 2, roll='backward')). Return weight 1.0 for EIDO if u is inside any window, else 0.0. The calendar is known in advance, so this is not look-ahead. No warm-up is needed beyond having a price. Returning the same target on consecutive days is fine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ramadan-eido-fnb-arifin-2026 --match yes` (or `--match no --note "..."`)

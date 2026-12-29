# Ramadan Effect in Turkey, Malaysia and Indonesia Equities (`ramadan-effect-chowdhry-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Did the Ramadan Effect Survive Its Own Discovery? Out-of-Sample Evidence from Turkey, Malaysia, Indonesia and the United States, 1990–2026 (Mohammad Azhan Chowdhry, 2026). https://doi.org/10.2139/ssrn.7706198
- Found by: ssrn (`doi:10.2139/ssrn.7706198`); text used: full text (https://zenodo.org/records/25504765/files/Chowdhry_2026_Did_the_Ramadan_Effect_Survive_IIR-WP-2026-02_v2.pdf), read in memory, references and proofs removed (1,591 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines one calendar rule, long over each Ramadan and otherwise in cash, on the Turkish, Malaysian and Indonesian stock markets. Daily closes of US-listed country ETFs and a fixed table of Ramadan dates are enough to test it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract); our own choice: Country ETFs stand in for the national indices
- Rule 2: found in the paper (Section 4.1, Ramadan dates); our own choice: Hard-coded date table
- Rule 3: found in the paper (Section 4.2, Trading rule); our own choice: NYSE sessions and deciding one session ahead of the fill
- Rule 4: found in the paper (Section 4.2, Trading rule); our own choice: NYSE sessions and deciding one session ahead of the fill
- Rule 5: found in the paper (Section 4.4, Subperiods and pooling); our own choice: Equal weights set at entry and left to drift
- Rule 6: found in the paper (Section 6.2, Implications for halal portfolios)

## Notes from extraction to coding
Hard-code (S, Eid al-Fitr) pairs, with L = Eid minus 1 calendar day:
2015-06-18/2015-07-17, 2016-06-06/2016-07-06, 2017-05-27/2017-06-25, 2018-05-16/2018-06-15, 2019-05-06/2019-06-04, 2020-04-24/2020-05-24, 2021-04-13/2021-05-13, 2022-04-02/2022-05-02, 2023-03-23/2023-04-21, 2024-03-11/2024-04-10, 2025-03-01/2025-03-30, 2026-02-18/2026-03-20, 2027-02-08/2027-03-09, 2028-01-28/2028-02-26, 2029-01-16/2029-02-14, 2030-01-05/2030-02-04, 2030-12-26/2031-01-24, 2031-12-15/2032-01-14, 2032-12-04/2033-01-02, 2033-11-23/2033-12-23, 2034-11-12/2034-12-12, 2035-11-01/2035-12-01.

Timing: for decision date d, let nn be the second NYSE session after d. in_window = S <= nn <= L for any pair. If in_window and no position is held, return 1/3 in each ETF. If not in_window and a position is held, return all zeros. Otherwise return no change.

Compute future NYSE sessions from the calendar only, never from the price index. Skip weekends and the scheduled NYSE holidays: New Year's Day, Martin Luther King Day, Washington's Birthday, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with the usual weekend observance rules (a Saturday New Year's Day is not observed on the Friday). Unscheduled closures can be ignored.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ramadan-effect-chowdhry-2026 --match yes` (or `--match no --note "..."`)

# SIP-Date Effect on the NIFTY 50 (`sip-dates-india-etf-lalwani-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Scheduled Retail Flows and Index Returns: The SIP-Date Effect on the NIFTY 50, 2016–2026 (Abhishek Lalwani, 2026). https://doi.org/10.5281/zenodo.25542725
- Found by: openalex (`doi:10.5281/zenodo.25542725`); text used: full text (https://zenodo.org/records/25542726/files/paper1_sip_date_effect.pdf), read in memory, references and proofs removed (3,457 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's rule is a pure calendar rule (hold the NIFTY 50 over the four monthly instalment sessions, otherwise cash), which daily closes of a US-listed NIFTY 50 ETF can test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: 0.061
- Where: Section 4.7: long the NIFTY 50 over SIP sessions, otherwise cash, effect era January 2023 to 17 July 2026, net of 0.04% per round trip, in-sample. The paper gives annualised volatility of 6.1% and a compounded total return of +34.2%, but no Sharpe ratio or annualised return.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.7 Economic size); our own choice: Using the INDY ETF in place of the index
- Rule 2: found in the paper (Section 2, Trading calendar); our own choice: The approximation of the NSE list by fixed-date holidays and Good Friday
- Rule 3: found in the paper (Section 3, Instalment sessions)
- Rule 4: our own choice: Mapping NSE SIP sessions to New York sessions
- Rule 5: found in the paper (Section 3, Costs); our own choice: The decision two sessions ahead, forced by the engine's next-close execution
- Rule 6: found in the paper (Section 4.7 Economic size); our own choice: Running the rule in all years without any era condition

## Notes from extraction to coding
Build the calendars algorithmically from the decision date, without looking at future price rows.

NYSE sessions are weekdays excluding these holidays:
- New Year's Day (a Sunday holiday moves to Monday; a Saturday one is not observed)
- Third Monday of January
- Third Monday of February
- Good Friday (from the Gregorian Easter algorithm)
- Last Monday of May
- 19 June from 2022, observed on Friday or Monday if on a weekend
- 4 July, observed on Friday or Monday if on a weekend
- First Monday of September
- Fourth Thursday of November
- 25 December, observed on Friday or Monday if on a weekend

One-off closures (2018-12-05, 2025-01-09) are not known in advance and can be ignored.

NSE holidays are not shifted when they fall on a weekend.

When building the set of holding sessions, include SIP dates from the previous and next month around d, so that month and year boundaries work. For example, 1 January is an NSE session but an NYSE holiday, so its holding session is the next NYSE session.

Return the target weight on every decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sip-dates-india-etf-lalwani-2026 --match yes` (or `--match no --note "..."`)

# Indonesian End-of-Month Premium (Last Two Days) (`eom-indonesia-roup-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: The Turn of the Month Is at the End of the Month in Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and Decay, 2000–2026 (Abdul Roup, 2026). https://doi.org/10.5281/zenodo.24680410
- Found by: openalex (`doi:10.5281/zenodo.24680410#indonesian-end-of-month-premium-last-two-days`); text used: full text (https://zenodo.org/records/24680411/files/paper.pdf), read in memory, references and proofs removed (1,911 characters)
- One of several strategies in this paper: Indonesian End-of-Month Premium (Last Two Days): Hold EIDO only over the last two trading sessions of each calendar month and stay in cash otherwise. The author found this window after inspecting the day-by-day return profile.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines this timing rule: hold the Jakarta market only on the last two trading days of each month and cash otherwise. It needs only daily closes, and EIDO is a close US-listed proxy for the Indonesian index.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.73, annual return: None, annual vol: None
- Where: Section 5, text below Table 4 (p. 6): Jakarta end-of-month variant (last two trading days, 9.9% exposure), gross of costs, Jakarta Composite, 2000–2026.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Strategy accounting, pp. 3-4); our own choice: Using EIDO as the traded instrument.
- Rule 2: found in the paper (Section 3.2, p. 5); our own choice: Counting sessions on the NYSE calendar.
- Rule 3: found in the paper (Section 7, limitation (6)); our own choice: The decision-day offsets that reproduce the window under next-close execution.
- Rule 4: found in the paper (Section 2, Strategy accounting)

## Notes from extraction to coding
The function cannot see future dates, so compute k from a rule-based NYSE calendar for the current month: weekdays after today up to month-end, excluding NYSE holidays. The holidays that can affect the last few sessions of a month are Good Friday (compute Easter, possible in late March), Memorial Day (last Monday of May) and Thanksgiving (fourth Thursday of November, e.g. 28 November in 2019 and 2024). For completeness also exclude the other regular holidays. New Year's Day falling on a Saturday is not observed on 31 December. Half-day sessions count as sessions. Return the target on every daily call: 1.0 if k is 2 or 3, else 0. No price history is needed beyond EIDO existing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review eom-indonesia-roup-2026 --match yes` (or `--match no --note "..."`)

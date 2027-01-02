# Jakarta End-of-Month Premium (Last Two Trading Days) (`jakarta-month-end-roup-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: The Turn of the Month Is at the End of the Month in Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and Decay, 2000–2026 (Abdul Roup, 2026). https://doi.org/10.5281/zenodo.24680410
- Found by: openalex (`doi:10.5281/zenodo.24680410#indonesian-end-of-month-premium-last-two-days`); text used: full text (https://zenodo.org/records/24680411/files/paper.pdf), read in memory, references and proofs removed (1,911 characters)
- One of several strategies in this paper: Indonesian End-of-Month Premium (Last Two Days): Hold EIDO only over the last two trading sessions of each calendar month and stay in cash otherwise. The author found this window after inspecting the day-by-day return profile.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The author tests a real rule, but it is a day-specific effect on the Jakarta exchange, and our data offer no way to trade that market. EIDO is a country fund trading in New York hours, which cannot carry such an effect, and the Jakarta Composite ticker can only be used as a signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.73, annual return: None, annual vol: None
- Where: Section 5, p. 6, text below Table 4: Jakarta end-of-month variant (long only the last two trading days), Jakarta Composite, gross of costs, 2000–2026.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review jakarta-month-end-roup-2026 --match yes` (or `--match no --note "..."`)

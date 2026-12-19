# Pre-Holiday Effect in Indian Equities (INDA) (`pre-holiday-india-inda-tadepalli-2021`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: An Inquiry into the Persistence of Holiday Effect on Stock Markets in India: Insights and Perspectives on a Seasonal Anomaly (Meher Shiva Tadepalli, Ravi Kumar Jain, Bhimaraya A. Metri, 2021). https://doi.org/10.1177/23197145211016894
- Found by: openalex (`doi:10.1177/23197145211016894`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's pre-holiday effect can be tested as a calendar rule on an India ETF (INDA) around fixed-date Indian exchange holidays, using only daily closes. Only the abstract was available, so every detail is assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the holiday list with pandas for each year from 2016 to 2026. For each holiday date H that falls on a weekday, P is the previous weekday, stepping back while it is also a holiday date. On decision date d, compute d + 2 weekdays. If it is in the P set, return weight 1.0 for INDA; otherwise return 0. If the next session is not the next weekday (for example a US holiday), accept the small misalignment. No tuning.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pre-holiday-india-inda-tadepalli-2021 --match yes` (or `--match no --note "..."`)

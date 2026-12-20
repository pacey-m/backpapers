# Adaptive Weekday Calendar Implied Trading Strategy on Bitcoin (`adaptive-weekday-its-btc-khuntia-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Adaptive calendar effects and volume of extra returns in the cryptocurrency market (Sashikanta Khuntia, Jamini Kanta Pattanayak, 2021). https://doi.org/10.1108/ijoem-06-2020-0682
- Found by: openalex (`doi:10.1108/ijoem-06-2020-0682`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes an 'implied trading strategy' that trades on day-of-week calendar effects in crypto, which can be implemented from daily BTC-USD prices. Only the abstract is available, so all details are assumptions and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight set on decision date t applies to the return of day t+2. Use returns where the date's weekday (UTC) equals weekday(t+2), over the last 364 returns ending at t. Return weight 1.0 if mean>0 else 0.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review adaptive-weekday-its-btc-khuntia-2021 --match yes` (or `--match no --note "..."`)

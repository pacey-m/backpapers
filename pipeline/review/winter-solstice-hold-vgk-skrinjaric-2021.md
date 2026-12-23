# Winter Solstice to Spring Equinox Hold (SAD_W) on European Equities (`winter-solstice-hold-vgk-skrinjaric-2021`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Does the Croatian Stock Market Have Seasonal Affective Disorder? (Tihana Škrinjarić, Branka Marasović, Boško Šego, 2021). https://doi.org/10.3390/jrfm14020089
- Found by: openalex (`doi:10.3390/jrfm14020089`); text used: open-access PDF (https://www.mdpi.com/1911-8074/14/2/89/pdf?version=1614243052), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's simulated strategy (SAD_W) is a calendar rule: hold the index from the winter solstice to the spring equinox and stay in cash otherwise. It can be tested with daily prices of a European equity ETF as a proxy for the Croatian index.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the calendar date of the decision session: weight 1 if (month==12 and day>=21) or month in (1,2) or (month==3 and day<=19), else 0. No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review winter-solstice-hold-vgk-skrinjaric-2021 --match yes` (or `--match no --note "..."`)

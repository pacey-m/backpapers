# Lunar New Year Window Long on Hong Kong ETF (`lunar-new-year-window-ewh-mcguinness-2011`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Comparison of the ‘turn-of-the-month’ and lunar new year return effects in three Chinese markets: Hong Kong, Shanghai and Shenzhen (Paul B. McGuinness, Richard D. F. Harris, 2011). https://doi.org/10.1080/09603107.2010.548782
- Found by: openalex (`doi:10.1080/09603107.2010.548782#chinese-lunar-new-year-window-on-ewh-fxi`); text used: abstract only (no open full text)
- One of several strategies in this paper: Chinese Lunar New Year window on EWH/FXI: Long EWH (or FXI) from the close three sessions before the Lunar New Year holiday to one session after reopening, using a hard-coded table of Lunar New Year dates for 2018-2026, otherwise cash; decided daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Chinese Lunar New Year effect concentrated in the three sessions before and one session after the holiday. It can be tested by holding a Hong Kong ETF over that window using a hard-coded table of holiday dates.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the NYSE session calendar from the EWH price index. Entry session = the 3rd session strictly before D. Exit session = the first session with date >= D + 4 days. Emit weight 1.0 on the decision dates from (entry session - 1) up to but excluding (exit session - 1), and 0 otherwise, so that fills occur at the entry and exit closes. If the lookahead needed to find future sessions is not available, compute window dates from the hard-coded calendar and the pandas business-day calendar approximation, using the NYSE sessions already seen. Weights are 0 outside the windows.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: weights_sane: 2017-12-28: weights() raised OutOfBoundsDatetime: Out of bounds microsecond timestamp: -9223372108800000000 | deterministic: 2017-12-28: weights() raised OutOfBoundsDatetime: Out of bounds microsecond timestamp: -9223372108800000000 | no_input_mutation: weights() raised OutOfBoundsDatetime: Out of bounds microsecond timestamp: -9223372108800000000

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lunar-new-year-window-ewh-mcguinness-2011 --match yes` (or `--match no --note "..."`)

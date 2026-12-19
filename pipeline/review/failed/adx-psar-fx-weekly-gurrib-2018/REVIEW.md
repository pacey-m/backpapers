# ADX plus Parabolic SAR Trend System on USD Currency Pairs (`adx-psar-fx-weekly-gurrib-2018`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Performance of the Average Directional Index as a market timing tool for the most actively traded USD based currency pairs (Ikhlaas Gurrib, 2018). https://doi.org/10.21511/bbs.13(3).2018.06
- Found by: openalex (`doi:10.21511/bbs.13(3).2018.06`); text used: abstract only (open-access PDF: GET https://www.businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/10757/BBS_2018_03_Gurrib.pdf failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1087)>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes an ADX trend-strength system with a Parabolic SAR for direction/stops, applied to USD currency pairs on weekly data; this can be computed from daily/weekly prices of G10 pairs, with standard parameters filling the gaps.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly bars: group daily closes by ISO week; high = max close, low = min close, close = last close. Use Wilder smoothing for ATR, +DM, -DM and ADX. Parabolic SAR: initialise trend from the first two bars' close direction, with the extreme point and acceleration updated as usual. Return flat for any pair with insufficient history.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review adx-psar-fx-weekly-gurrib-2018 --match yes` (or `--match no --note "..."`)

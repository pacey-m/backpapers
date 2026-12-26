# ADX and Parabolic SAR Trend Timing on Major Dollar Pairs (`adx-sar-fx-gurrib-2018`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Performance of the Average Directional Index as a market timing tool for the most actively traded USD based currency pairs (Ikhlaas Gurrib, 2018). https://doi.org/10.21511/bbs.13(3).2018.06
- Found by: openalex (`doi:10.21511/bbs.13(3).2018.06`); text used: abstract only (open-access PDF: GET https://www.businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/10757/BBS_2018_03_Gurrib.pdf failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1087)>)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The ADX and Parabolic SAR trend system can be computed on G10 currency pairs from daily rates, using weekly bars built from daily closes. Only the abstract was available, so the indicator settings and entry and exit logic are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use all history passed to the function (up to about 700 sessions, about 140 weekly bars). The current week is complete on the decision date and is included as the last bar. Drop NaN daily values per pair before building bars. If a pair has fewer than 28 weekly bars, give it weight 0. The first ADX exists at the 28th bar (14 DM/TR values give the first DI and DX at bar 15, and 14 DX values give ADX at bar 28). Run the SAR from the second bar, independently of the ADX warm-up. In the update step, 'previous two bars' means t-1 and t-2 (only t-1 if t-2 does not exist). After a flip, do not apply further EP or AF updates on the same bar. Return a full target weight for all six pairs on every weekly call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adx-sar-fx-gurrib-2018 --match yes` (or `--match no --note "..."`)

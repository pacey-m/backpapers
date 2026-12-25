# Bitcoin 5-Day Mean-Return Momentum Rule (`btc-5d-meanreturn-nguyen-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do short-term momentum profits survive realised bid–ask spreads? Evidence from the Vietnamese physical gold market (Thanh Binh Nguyen, Van Trung Nguyen, Nguyen Anh Tuan, 2026). https://doi.org/10.59276/2734-9853/jebs.bav.1563
- Found by: openalex (`doi:10.59276/2734-9853/jebs.bav.1563#bitcoin-5-day-mean-return-rule`); text used: open-access PDF (https://jebs.hvnh.edu.vn/index.php/jebs/article/download/1563/2786), read in memory
- One of several strategies in this paper: Bitcoin 5-day mean-return rule: Long BTC-USD while the average daily return over the last 5 days is positive, otherwise cash. Daily rebalancing on the crypto calendar.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's short-window mean-return momentum rule (long when the average return over the last n days is positive, otherwise cash) can be applied to BTC-USD with daily closes. This entry uses Bitcoin on the crypto calendar with a 5-day window, so it differs from the gold entries.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 5 daily log returns; the signal is positive iff close[-1] > close[-6]. Weight is 1.0 or 0.0. If fewer than 6 closes are available, hold 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-5d-meanreturn-nguyen-2026 --match yes` (or `--match no --note "..."`)

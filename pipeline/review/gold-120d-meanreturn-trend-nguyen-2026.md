# Gold Futures 120-Day Mean-Return Trend (Long/Flat) (`gold-120d-meanreturn-trend-nguyen-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do short-term momentum profits survive realised bid–ask spreads? Evidence from the Vietnamese physical gold market (Thanh Binh Nguyen, Van Trung Nguyen, Nguyen Anh Tuan, 2026). https://doi.org/10.59276/2734-9853/jebs.bav.1563
- Found by: openalex (`doi:10.59276/2734-9853/jebs.bav.1563#gold-120-day-mean-return-rule-on-futures`); text used: open-access PDF (https://jebs.hvnh.edu.vn/index.php/jebs/article/download/1563/2786), read in memory
- One of several strategies in this paper: Gold 120-day mean-return rule on futures: Long GC=F when the mean daily return over the last 120 sessions is positive, otherwise flat. Daily rebalancing. This is the paper's low-turnover variant.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's low-turnover 120-day mean-return rule needs only daily gold prices. It can be tested on COMEX gold futures (GC=F) as a long-or-flat trend rule with a much longer horizon than the paper's main 1-5 day rules.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports a net risk-return ratio of 0.35 for the 120-day rule, against 1.36 for buy-and-hold, on Vietnamese gold quotes. It is a compounded-return ratio, not an annualised Sharpe ratio, so it is not entered here.

## Notes from extraction to coding
Use simple daily returns of GC=F (pct_change) over the last 120 observations; the mean is positive when the 120-day price ratio is above 1, roughly. Return weight 1.0 or 0.0 each day. Return flat (0) if fewer than 121 closes are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gold-120d-meanreturn-trend-nguyen-2026 --match yes` (or `--match no --note "..."`)

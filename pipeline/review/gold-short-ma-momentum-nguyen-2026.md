# Short-Window Mean-Return Momentum on Gold (`gold-short-ma-momentum-nguyen-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do short-term momentum profits survive realised bid–ask spreads? Evidence from the Vietnamese physical gold market (Thanh Binh Nguyen, Van Trung Nguyen, Nguyen Anh Tuan, 2026). https://doi.org/10.59276/2734-9853/jebs.bav.1563
- Found by: openalex (`doi:10.59276/2734-9853/jebs.bav.1563`); text used: open-access PDF (https://jebs.hvnh.edu.vn/index.php/jebs/article/download/1563/2786), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core signal is a simple moving-average momentum rule (long when the mean return over the last n days is positive, otherwise cash). It can be tested on gold with daily prices. We use the GLD gold ETF as the proxy for the Vietnamese dealer quotes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports a risk-return ratio (compounded return / vol), not a Sharpe ratio, and none matches this specification. Net results at 1-5 day windows are negative.

## Notes from extraction to coding
Signal = mean of simple daily returns over the last 5 sessions (needs 6 closes). Weight is 1.0 if the mean is above 0, else 0. No signal when there is insufficient history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gold-short-ma-momentum-nguyen-2026 --match yes` (or `--match no --note "..."`)

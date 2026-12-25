# Lunar Moon Festival Effect in East Asian Equities (`lunar-festival-kuo-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The lunar moon festival and the dark side of the moon (Jing‐Ming Kuo, Jerry Coakley, Andrew Wood, 2010). https://doi.org/10.1080/09603107.2010.507172
- Found by: openalex (`doi:10.1080/09603107.2010.507172`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is a calendar window around the Mid-Autumn (Lunar Moon) Festival, whose dates are known in advance, and it can be traded with daily prices of East Asian country ETFs. Only the abstract is available, so the window and the portfolio construction are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Store the festival dates as a constant list of pd.Timestamp. With t the last date in the price history, compute u = t + pd.offsets.BDay(2); in_window = any(abs((u - f).days) <= 7 for f in dates). Return the three -1/3 weights when in_window and flat, 'no change' when in_window and already short, zero weights when not in_window and holding, and 'no change' or zeros when flat and outside the window. No price lookback is needed. Years beyond the table give no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lunar-festival-kuo-2010 --match yes` (or `--match no --note "..."`)

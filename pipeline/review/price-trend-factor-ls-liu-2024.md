# Moving-Average Trend Factor, Long-Short S&P 500 Stocks (price-only proxy of the China trend factor) (`price-trend-factor-ls-liu-2024`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Trend Factor in China: The Role of Large Individual Trading (Yang Liu, Guofu Zhou, Yingzi Zhu, 2024). https://doi.org/10.1093/rapstu/raae003
- Found by: openalex (`doi:10.1093/rapstu/raae003`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. The price half of the trend factor (cross-sectional forecasts from moving-average price ratios) can be built from S&P 500 daily closes. The volume half, and the Chinese market itself, cannot, so this is a loose, low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Handle NaNs by dropping stocks missing any ratio. Use weekly decision dates inside the available window to build the past 52 cross-sections; if fewer than 26 are available, return no change or flat. Regression via numpy lstsq. Ratios at date s must use only data up to s, and the return label runs from s to the next weekly date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-trend-factor-ls-liu-2024 --match yes` (or `--match no --note "..."`)

# Liquidity Risk Beta Long-Short (Price-Only Proxy) (`liquidity-beta-pastor-2003`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Liquidity Risk and Expected Stock Returns (Ľuboš Pástor, Robert F. Stambaugh, 2003). https://doi.org/10.3386/w8462
- Found by: openalex (`doi:10.3386/w8462`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w8462)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea (sort stocks on their sensitivity to market-wide liquidity shocks, long high and short low) can be approximated with S&P 500 daily prices by measuring market-wide short-term return reversal without volume. It is a loose proxy, because the paper's liquidity measure also uses dollar volume.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Slice the last 500 rows of the price frame before anything else. The universe columns change over time: compute L(t) from whatever columns are present, excluding SPY, IWM, IWD and IWF from the stock cross-section, and do not forward-fill missing prices into returns. The first month in the slice is dropped from the liquidity estimates, but its last close is the base for the next month's return. Skip stocks whose day-pair regression is rank-deficient (for example, sign constant over the month); use numpy lstsq. Innovations need two earlier L values, so expect about 21 innovations from about 23 months of L. Require at least 18 innovations and a full set of monthly returns over exactly those months. Break ties in beta by ticker name so the result is deterministic. The function can be stateless.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review liquidity-beta-pastor-2003 --match yes` (or `--match no --note "..."`)

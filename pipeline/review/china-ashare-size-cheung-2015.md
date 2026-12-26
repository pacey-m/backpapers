# Size Premium in China A-Shares (Small Minus Large) (`china-ashare-size-cheung-2015`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Value, Size, Momentum, Dividend Yield, and Volatility in China’s A-Share Market (Christopher Cheung, George R. Hoguet, Sunny Ng, 2015). https://doi.org/10.3905/jpm.2015.41.5.057
- Found by: openalex (`doi:10.3905/jpm.2015.41.5.057`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's size premium in China A-shares can be tested with US-listed ETFs that track small-cap and large-cap A-share indices. The other factors need accounting data or an A-share stock universe that the engine does not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the same weights {ASHS: 0.5, ASHR: -0.5} at every month-end once both series have a close on that date. No lookback is needed. If either close is missing (NaN), return zero weights for both.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review china-ashare-size-cheung-2015 --match yes` (or `--match no --note "..."`)

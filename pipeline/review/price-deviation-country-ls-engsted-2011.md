# Long-Run Price Deviation Value Proxy, Country ETF Long-Short (`price-deviation-country-ls-engsted-2011`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Log-Linear Return Approximation, Bubbles, and Predictability (Tom Engsted, Thomas Quistgaard Pedersen, Carsten Tanggaard, 2011). https://doi.org/10.1017/s0022109012000191
- Found by: openalex (`doi:10.1017/s0022109012000191`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's tradable implication is that a high dividend-price ratio predicts higher returns. Dividend data is unavailable, so I test a price-only valuation proxy: a long-short country ETF rotation on the deviation of price from its long-run average. Only the abstract was available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The history window is at most about 700 sessions, so use exactly the last 650 closes (including the decision date) for the mean. Drop NaN tickers on each date. If fewer than 8 ETFs are valid, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-deviation-country-ls-engsted-2011 --match yes` (or `--match no --note "..."`)

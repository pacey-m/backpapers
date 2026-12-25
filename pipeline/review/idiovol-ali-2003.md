# Idiosyncratic Volatility as Arbitrage Risk (Long Calm, Short Noisy Stocks) (`idiovol-ali-2003`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Arbitrage risk and the book-to-market anomaly (Ashiq Ali, Lee‐Seok Hwang, Mark A. Trombley, 2003). https://doi.org/10.1016/s0304-405x(03)00116-8
- Found by: openalex (`doi:10.1016/s0304-405x(03)00116-8`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's book-to-market interaction needs accounting data, but its arbitrage-risk measure, idiosyncratic volatility (catalogued as IdioVolAHT), needs only daily prices and can be tested as a long-short sort on S&P 500 members. Only the citation was available, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Exclude the SPY column from the candidate stocks. SPY's weight is always 0, even if it appears among the members' columns. Do not forward-fill missing prices when computing returns: a return exists only if both consecutive closes exist. The residual standard deviation can use ddof=1; this does not materially affect the ranking when observation counts are similar. Break ties by ticker name so the result is deterministic. If n is 0, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review idiovol-ali-2003 --match yes` (or `--match no --note "..."`)

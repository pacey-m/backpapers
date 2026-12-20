# Low-Volatility 20-Stock S&P 500 Sleeve (price-only proxy) (`lowvol-top20-sp500-helm-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Three Pre-Registered Bets: A One-Shot Out-of-Sample Test of Retail Strategy Candidates (Christopher Helm, 2026). https://doi.org/10.6084/m9.figshare.34781529
- Found by: openalex (`doi:10.6084/m9.figshare.34781529#low-volatility-20-stock-us-equity-sleeve`); text used: abstract only (no open full text)
- One of several strategies in this paper: Low-volatility 20-stock US equity sleeve: Each month, hold the 20 S&P 500 members with the lowest trailing volatility of daily returns (for example over 252 sessions) in equal weight, long-only. The paper's quality screen needs fundamentals, so this would be a price-only proxy of sleeve C.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The low-volatility 20-stock sleeve can be built from S&P 500 point-in-time daily closes as a price-only proxy; the quality screen needs fundamentals and is dropped. It is a long-only stock-selection rule, distinct from the main trend-following ETF entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision; the engine executes at the next close. Use pct_change over the last 252 closes of each current member, dropping columns with fewer than 240 non-NaN returns. Break ties by column order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lowvol-top20-sp500-helm-2026 --match yes` (or `--match no --note "..."`)

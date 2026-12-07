# Trend-Following Risk-Parity ETF Portfolio (Pre-Registered Bet A) (`trend-risk-parity-etf-helm-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Three Pre-Registered Bets: A One-Shot Out-of-Sample Test of Retail Strategy Candidates (Christopher Helm, 2026). https://doi.org/10.6084/m9.figshare.34781529
- Found by: openalex (`doi:10.6084/m9.figshare.34781529`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The main frozen bet (A) is a trend-following risk-parity portfolio of ETFs, which can be built from daily ETF closes. Only the abstract is available, so the universe, trend filter and volatility window are standard choices that we document as assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
At least 201 sessions of history are needed before the first decision; return zero weights (all cash) until every ETF has 200 closes and 60 returns. Normalise the inverse-volatility weights across all eight ETFs before applying the trend filter, so the total invested weight is below 1 when some ETFs are out of trend. If an ETF's volatility is zero or NaN, give it weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trend-risk-parity-etf-helm-2026 --match yes` (or `--match no --note "..."`)

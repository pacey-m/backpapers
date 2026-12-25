# Crypto Monthly Options-Expiry Entry (Last Friday, Five-Day Hold) (`crypto-expiry-timing-kushala-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Study on Rupee Cost Averaging Through Flexible SIPs (Ashwini V L Kushala, 2026). https://doi.org/10.5281/zenodo.18546366
- Found by: openalex (`doi:10.5281/zenodo.18546366#crypto-monthly-expiry-timing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto monthly expiry timing: Apply the same expiry-day entry to BTC-USD and ETH-USD in equal weights, using the last Friday of each month (the usual crypto derivatives expiry): buy at that day's close, hold five days, otherwise stay in cash. Daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The expiry-day entry rule needs only the calendar and daily BTC and ETH prices. It applies the idea to a different market from the main entry, so its returns should differ.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use calendar arithmetic on the decision date only: nxt = t + 1 day is an expiry day if nxt.weekday() == 4 and (nxt + 7 days).month != nxt.month. For the exit, apply the same test to t - 4 days. The two conditions never fall on the same day. Return 'no change' on all other days, including before the first entry (the portfolio starts in cash). Do not backfill an entry if the backtest starts inside a holding window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-expiry-timing-kushala-2026 --match yes` (or `--match no --note "..."`)

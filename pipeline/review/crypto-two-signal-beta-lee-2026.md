# Two-Signal Tactical Beta on Bitcoin, Ether and Litecoin (`crypto-two-signal-beta-lee-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Fund Manager Beta in Tactical Asset Allocation (Woongki Lee, 2026). https://doi.org/10.31235/osf.io/u8kps_v1
- Found by: openalex (`doi:10.31235/osf.io/u8kps_v1#two-signal-tactical-beta-on-crypto`); text used: abstract only (no open full text)
- One of several strategies in this paper: Two-signal tactical beta on crypto: The same monthly rule (positive past-month return adds +1, 30-day volatility above 365-day volatility adds -1) applied in equal slices to BTC-USD, ETH-USD and LTC-USD on the crypto calendar.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only daily closes of three crypto pairs: the sign of the past-month return and short-term against long-term volatility. It differs from the main entry by trading crypto on its own calendar.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last daily close of each calendar month in the history passed in; the decision date is itself a month-end, so the previous month-end is the last close of the prior calendar month. Evaluate each coin separately on its own non-missing closes. Require at least 366 closes (365 returns); otherwise that coin's weight is 0. Use ddof=1 for both standard deviations; no annualisation is needed since only the two are compared. Weights are exactly +1/3, 0 or -1/3.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-two-signal-beta-lee-2026 --match yes` (or `--match no --note "..."`)

# Two-Signal Tactical Beta: Return Opportunity minus Rising Risk (`manager-beta-lee-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Fund Manager Beta in Tactical Asset Allocation (Woongki Lee, 2026). https://doi.org/10.31235/osf.io/u8kps_v1
- Found by: openalex (`doi:10.31235/osf.io/u8kps_v1`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a market-timing rule that raises exposure when short-term expected returns are favourable and cuts it when risk is expected to rise. Both signals can be estimated from daily prices, although every detail has to be assumed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
For each market, drop NaNs from its own price column before computing the signals, and require at least 253 valid closes (252 returns). Use ddof=1 for both standard deviations. Return a weight for all eight tickers on every month-end, including zeros. The first decision needs no special handling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review manager-beta-lee-2026 --match yes` (or `--match no --note "..."`)

# Conditional Volatility Targeting on Bitcoin (`conditional-voltarget-btc-bongaerts-2020`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Conditional Volatility Targeting (Dion Bongaerts, Xiaowei Kang, Mathijs A. van Dijk, 2020). https://doi.org/10.1080/0015198x.2020.1790853
- Found by: openalex (`doi:10.1080/0015198x.2020.1790853#conditional-vol-targeting-on-btc`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/0015198X.2020.1790853?needAccess=true)
- One of several strategies in this paper: Conditional vol targeting on BTC: Apply the same extreme-state volatility scaling (top/bottom quintile of 126-day realized volatility) to BTC-USD with daily rebalancing, long-only with a cap of 1.5.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes conditional volatility targeting: scale exposure only when volatility is in its top or bottom quintile. That can be applied to BTC-USD daily closes and is a different asset from the main SPY entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the full available price window (up to about 700 days). Compute the rolling 126-day volatility series, then take the percentiles and the median over all its values including today's. If fewer than 250 values exist, return weight 0. Use the 365 annualization. The median-to-current-volatility ratio is only used in the extreme states. Crypto fees (25 bps per unit traded) are applied by the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review conditional-voltarget-btc-bongaerts-2020 --match yes` (or `--match no --note "..."`)

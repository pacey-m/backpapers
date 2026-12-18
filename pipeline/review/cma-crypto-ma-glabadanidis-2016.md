# Combination Moving Average Timing on Crypto Pairs (`cma-crypto-ma-glabadanidis-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Timing the Market with a Combination of Moving Averages (Paskalis Glabadanidis, 2016). https://doi.org/10.1111/irfi.12107
- Found by: openalex (`doi:10.1111/irfi.12107#cma-on-crypto-pairs`); text used: abstract only (no open full text)
- One of several strategies in this paper: CMA on crypto pairs: Apply the same combination of moving averages to BTC-USD, ETH-USD and LTC-USD. Weight each at f/3, with daily rebalancing and the rest in cash.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The combination-of-moving-averages rule needs only daily closes, so it can be applied to BTC, ETH and LTC. The instruments and windows are adapted, which lowers confidence to low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute SMAs from daily closes including the current day. Skip a coin (weight 0) if it has fewer than 40 closes. Return weights each day, which is no-change-free target weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cma-crypto-ma-glabadanidis-2016 --match yes` (or `--match no --note "..."`)

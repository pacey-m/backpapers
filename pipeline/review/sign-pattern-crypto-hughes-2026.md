# Three-Day Sign-Pattern Matching on Large Cryptocurrencies (`sign-pattern-crypto-hughes-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: A sharp memory threshold for adapting to unknown signal strength in predictable returns (Tyler B. Hughes, 2026). https://doi.org/10.5281/zenodo.25626928
- Found by: openalex (`doi:10.5281/zenodo.25626928#sign-pattern-matching-on-crypto-pairs`); text used: open-access PDF (https://zenodo.org/records/25626929/files/when-can-one-trading-rule-match-two-signal-strengths-v1.pdf), read in memory
- One of several strategies in this paper: Sign-pattern matching on crypto pairs: Apply the same 3-day pattern score daily to BTC-USD, ETH-USD, LTC-USD, XRP-USD and BCH-USD, going long or short each coin with volatility-scaled weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's score for repeated sign words needs only daily closes, so it can be applied to five crypto pairs. This is a different market from a single-instrument main entry, though it is a loose test of a purely theoretical result.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute signs per coin from the price window without forward-filling missing prices; a missing price makes the adjacent returns undefined. Leading NaNs (before a coin's history starts) simply yield no pairs. With t as the last row, the pairs use j from the first index with a complete word up to t-2. The current word (ending at t) is never part of the training pairs, and neither is the word ending at t-1. For volatility, require all of the last 30 returns to be finite. Always return a full weight vector (0 for inactive coins), not 'no change'. The history is about 50 days at the start of 2018 for the coins listed on Yahoo from 2017-11-09, which is enough for both the 40-pair minimum and the 30-day volatility, so do not demand a longer warm-up.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sign-pattern-crypto-hughes-2026 --match yes` (or `--match no --note "..."`)

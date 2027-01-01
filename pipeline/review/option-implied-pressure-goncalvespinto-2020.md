# Option-Implied Minus Traded Stock Price (DOTS) Long-Short (`option-implied-pressure-goncalvespinto-2020`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Why Do Option Prices Predict Stock Returns? The Role of Price Pressure in the Stock Market (Luis Goncalves-Pinto, Bruce D. Grundy, Allaudeen Hameed, Thijs van der Heijden, Yichao Zhu, 2020). https://doi.org/10.1287/mnsc.2019.3398
- Found by: openalex (`doi:10.1287/mnsc.2019.3398`); text used: full text (https://minerva-access.unimelb.edu.au/bitstreams/42b0e452-d345-59f2-8c1c-46da0e9af5c7/download), read in memory, references and proofs removed (5,017 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors' signal, the gap between the stock value implied by put-call parity and the traded price (DOTS), needs daily bid and ask quotes, open interest and deltas for individual stock options. The engine has no options data, and a price-only reversal signal would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review option-implied-pressure-goncalvespinto-2020 --match yes` (or `--match no --note "..."`)

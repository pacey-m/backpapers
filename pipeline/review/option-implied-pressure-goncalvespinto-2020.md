# Option-Implied Price Gap with Stock Price Pressure (`option-implied-pressure-goncalvespinto-2020`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Why Do Option Prices Predict Stock Returns? The Role of Price Pressure in the Stock Market (Luis Goncalves-Pinto, Bruce D. Grundy, Allaudeen Hameed, Thijs van der Heijden, Yichao Zhu, 2020). https://doi.org/10.1287/mnsc.2019.3398
- Found by: openalex (`doi:10.1287/mnsc.2019.3398`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the gap between option-implied and observed stock prices, which needs option quotes or prices; no free daily closing-price series can supply it or approximate it. Only the price-pressure idea (short-term reversal) could be proxied, and that would be a different strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review option-implied-pressure-goncalvespinto-2020 --match yes` (or `--match no --note "..."`)

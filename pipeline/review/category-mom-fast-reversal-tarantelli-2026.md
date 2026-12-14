# Category Momentum with Fast Reversal on Crypto Perpetual Proxies (`category-mom-fast-reversal-tarantelli-2026`)

- Outcome: **published** on 2026-12-14 (AI-generated, unverified)
- Paper: A Two-Level Category Momentum and Fast-Reversal Strategy for Hyperliquid Perpetuals (Francesco Tarantelli, 2026). https://doi.org/10.5281/zenodo.25014451
- Found by: openalex (`doi:10.5281/zenodo.25014451`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a dollar-neutral crypto long-short strategy built from category momentum and one-day reversal. Daily prices of Yahoo crypto pairs can approximate it, so I implemented it from the abstract alone with simplified allocation.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Backtest starts once all coins have 30 days of history (most coins from 2017-11-09). If a category has fewer than 2 valid coins on a date, skip that category for ranking. If a side has no kept coins, hold that side at zero. Use inverse vol with a small floor to avoid division by zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review category-mom-fast-reversal-tarantelli-2026 --match yes` (or `--match no --note "..."`)

# Long-Run Reversal of Extreme Short-Run Winners (`extreme-winner-ltr-cherubini-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Extreme winners, not special memes? No robust evidence of a meme-specific long-run reversal after the 2021 retail squeeze (Jason Cherubini, 2026). https://doi.org/10.1108/rbf-06-2026-0335
- Found by: openalex (`doi:10.1108/rbf-06-2026-0335`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract finds that stocks with extreme short-run gains go on to underperform for years, whether or not they are meme stocks. That gives a price-only rule: short past extreme winners for a long holding period. We test it on S&P 500 members with SPY as the hedge, built from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify month-ends as the last index date of each (year, month) group in the price window; the current decision date counts as a month-end. A formation date needs at least 21 prior sessions in the window, otherwise skip it. Compute the cohort at each formation date from the columns of the current price frame: a stock needs non-NaN closes at m-21, at m and at the current date. Break ties by ticker name for determinism. Weights: -1/N for each distinct short name and +1.0 for SPY. Return all zeros if N == 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review extreme-winner-ltr-cherubini-2026 --match yes` (or `--match no --note "..."`)

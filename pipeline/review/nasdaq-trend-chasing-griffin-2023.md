# Next-Day Trend Chasing on the Nasdaq (`nasdaq-trend-chasing-griffin-2023`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Investor behavior over the rise and fall of Nasdaq (John M. Griffin, Jeffrey H. Harris, 2023). https://doi.org/10.57912/23890632
- Found by: openalex (`doi:10.57912/23890632`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies investor behaviour, but its central pattern (institutions buying Nasdaq the day after the market rises and selling after it falls) implies a clear daily trend-chasing rule that prices alone can test. The paper does not claim the rule is profitable, so this is a loose proxy built from the abstract.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 1-minute bars with the single decision time "close-1". The signal is (latest close of today's bars available at the decision) / (last regular-hours close of the previous session) - 1. Both prices must be on the same adjusted basis, so that dividends do not flip the sign. On early-close days "close-1" is relative to that day's actual close. Return the target weight on every decision (+1 or -1), and return 'no change' only for a zero signal or missing data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review nasdaq-trend-chasing-griffin-2023 --match yes` (or `--match no --note "..."`)

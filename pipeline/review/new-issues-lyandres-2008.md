# New Issues Puzzle: Short Recent IPOs, Long Small-Cap Growth (`new-issues-lyandres-2008`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The New Issues Puzzle: Testing the Investment-Based Explanation (Evgeny Lyandres, Le Sun, Lu Zhang, 2008). https://doi.org/10.1093/rfs/hhm058
- Found by: openalex (`doi:10.1093/rfs/hhm058`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's investment factor needs accounting data, but the new issues underperformance it studies can be tested with prices, using a recent-IPO ETF against a comparable non-issuer ETF. This is a loose proxy, based on the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights {IPO: -0.5, IWO: +0.5}, returned on every monthly rebalance so that drift is reset. Return zero weights if either ticker has no valid close yet. No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review new-issues-lyandres-2008 --match yes` (or `--match no --note "..."`)

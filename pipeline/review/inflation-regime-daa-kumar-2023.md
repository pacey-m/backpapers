# Inflation-Regime Dynamic Asset Allocation (`inflation-regime-daa-kumar-2023`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic Asset Allocation in an Inflationary Macro Regime (Kapil Kumar, 2023). https://ijtmh.com/index.php/ijtmh/article/view/166
- Found by: openalex (`title:dynamic asset allocation in an inflationary macro regime`); text used: abstract only (open-access PDF: GET https://ijtmh.com/index.php/ijtmh/article/download/166/164 failed: <urlopen error [Errno 101] Network is unreachable>)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes changing asset allocation with the inflation regime, which can be turned into a testable rule using market-based inflation indicators from ETF prices. The abstract states no specific rule, so this is a loose proxy built on our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep gross exposure at or below 2: floating-point sums of three 1/3 weights plus two 0.5 weights may exceed 2 by rounding, so use 0.3333 for the three-asset side. Return all-zero weights until there are 7 month-end closes for TIP, IEF and DBC, or if any traded price is missing. The current session is the month-end on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review inflation-regime-daa-kumar-2023 --match yes` (or `--match no --note "..."`)

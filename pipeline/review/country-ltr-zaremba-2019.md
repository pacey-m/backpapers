# Long-Term Reversal in Country Equity ETFs (`country-ltr-zaremba-2019`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: The Long-Run Reversal in the Long Run: Insights from Two Centuries of International Equity Returns (Adam Zaremba, Renatas Kizys, Muhammad Wajid Raza, 2019). https://doi.org/10.1016/j.jempfin.2019.11.007
- Found by: openalex (`doi:10.1016/j.jempfin.2019.11.007`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0927539819301033/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a cross-sectional long-term reversal across national equity indices, which can be tested with country ETFs using long past returns, long the worst long-term performers and short the best.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The engine gives about 700 sessions of history. Use the return from the oldest available close (up to 700 sessions back) to the close 252 sessions before the decision date; require at least 600 sessions of history, and ignore ETFs lacking it. Longs sum to +0.5, shorts to -0.5. Rank at month-end, ties broken by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-ltr-zaremba-2019 --match yes` (or `--match no --note "..."`)

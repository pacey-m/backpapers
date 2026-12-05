# Quarterly Losers Rotation Among Single-Country Equity ETFs (`country-etf-losers-veksler-2026`)

- Outcome: **published** on 2026-12-05 (AI-generated, unverified)
- Paper: Avoid the Winners? Momentum and Reversal Among Single-Market Equity ETFs (Vitaly Veksler, Saiteja Puppala, Eugene Pinsky, 2026). https://doi.org/10.3390/ijfs14120345
- Found by: openalex (`doi:10.3390/ijfs14120345`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a rule that can be computed from prices alone: rank fifteen single-country equity ETFs on past returns and hold an equal-weighted basket of the five worst performers, rebalanced quarterly. Daily ETF closes are enough to test it, though the ticker list and formation period are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use rebalance M and act only when the decision date's month is 3, 6, 9 or 12; otherwise return no change. At the first quarter-end with at least 64 sessions of history, form the portfolio. Before that, stay in cash with all weights 0. If an ETF lacks a price 63 sessions back, exclude it from the ranking, and still hold the 5 lowest remaining at 20% each. Break ties by ticker order in the instruments list.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-etf-losers-veksler-2026 --match yes` (or `--match no --note "..."`)

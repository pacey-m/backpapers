# Composite Factor Timing of Government Bonds (`bond-factor-timing-thomann-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Appendix to 'Factor-Based Tactical Bond Allocation and Interest Rate Risk Management' (Andreas Thomann, 2019). https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3147997
- Found by: openalex (`title:appendix to factor based tactical bond allocation and interest rate risk management`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a composite factor signal that times sovereign bonds against cash, which can be tested with US Treasury futures. The four factors are not named, so they are filled in with the standard bond-timing factors and the test is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last available close in each calendar month up to the decision date. Compute each return as a ratio of back-adjusted prices. If a back-adjusted price used as a denominator is zero, negative or missing, treat that market's return as unavailable. For the commodity average, use the available returns; if none are available, factor 4 is 0. Roll yield is read for ZT=F and ZN=F on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-factor-timing-thomann-2019 --match yes` (or `--match no --note "..."`)

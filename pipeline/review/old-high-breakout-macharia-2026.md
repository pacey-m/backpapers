# Intraday Continuation after the First Break of an Isolated Old High or Low (`old-high-breakout-macharia-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: The Merchant's Ledger of the Market: What One Caravan, Two Machines and Four Million Tests Learned About Price, Crowds and Time (Derrick Macharia, 2026). https://doi.org/10.5281/zenodo.25613656
- Found by: openalex (`doi:10.5281/zenodo.25613656`); text used: open-access PDF (https://zenodo.org/records/25613657/files/The_Merchants_Ledger_of_the_Market_v1.0.pdf), read in memory, references and proofs removed (2,241 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's best-earning rule (the Tokyo fixing on Japanese payment days) needs intraday currency prices the engine does not have. Its claim that price keeps going after first crossing a prominent, unbroken old high or low can be tested with intraday bars of liquid US ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision times are 09:45, 10:00, ... 15:45. The bar ending at the decision time is the latest completed bar. Build the candidate list from the history passed in at each call, so no level state is needed beyond the bar data: a level is unbroken up to the previous bar, and the latest bar is the crossing bar. If several old highs are crossed by the same bar, that is one long signal; the close only needs to be above at least one of the crossed levels. Do not enter until 40 prior sessions of bars are available. Skip bars that are missing. Return 'no change' when no position changes, so weights are not re-traded each quarter hour.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review old-high-breakout-macharia-2026 --match yes` (or `--match no --note "..."`)

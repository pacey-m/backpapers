# Forward Premium Carry: High-Rate Minus Low-Rate G10 Currencies vs USD (`hml-fx-carry-usd-burnside-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Cross Section of Foreign Currency Risk Premia and Consumption Growth Risk: Comment (Craig Burnside, 2011). https://doi.org/10.1257/aer.101.7.3456
- Found by: openalex (`doi:10.1257/aer.101.7.3456`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a comment on the forward premium puzzle, but the tradable idea is clear: borrow USD and lend high-interest foreign currencies, sorted by interest rate. G10 pairs with their interest rates support this directly, and I implemented it from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Confirm the sign convention of the engine's interest-rate difference (base minus quote presumably). The signal is the foreign currency's rate minus the USD rate. For USD_XXX pairs the foreign currency is the quote, so a high-carry foreign currency means a short position in the pair. If fewer than 6 pairs have data on a date, hold the prior weights or stay flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hml-fx-carry-usd-burnside-2011 --match yes` (or `--match no --note "..."`)

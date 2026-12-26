# Interwar Currency Carry Trade, Tested on G10 Currencies (`fx-carry-accominotti-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: If You're So Smart: John Maynard Keynes and Currency Speculation in the Interwar Years (Olivier Accominotti, David Chambers, 2016). https://doi.org/10.1017/s0022050716000589
- Found by: openalex (`doi:10.1017/s0022050716000589`); text used: abstract only (open-access PDF unreadable or too short)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract names two currency strategies, carry and momentum, and both can be tested directly on daily G10 currency pairs with their interest rates. Carry is described here and momentum is listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe is the nine pairs only. Use the engine's per-pair annual interest-rate difference (base minus quote); confirm that sign convention in the engine before flipping it for the USD_XXX pairs. No price history is needed beyond having a valid price on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-carry-accominotti-2016 --match yes` (or `--match no --note "..."`)

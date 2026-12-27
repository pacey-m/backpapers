# G10 Dollar Carry Trade (`dollar-carry-daniel-2017`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: The Carry Trade: Risks and Drawdowns (Kent Daniel, Robert J. Hodrick, Zhongjin Lu, 2017). https://doi.org/10.1561/104.00000051
- Found by: openalex (`doi:10.1561/104.00000051`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a G10 dollar-carry trade and a dollar-neutral carry trade, and both can be tested directly with the engine's currency pairs and interest rates. Only the abstract is available, so the construction details are standard assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Check the sign convention of the engine's interest-rate difference (presumably base rate minus quote rate). If so, the foreign-minus-US difference equals it for XXX_USD pairs and its negative for USD_XXX pairs. If some pairs lack a price or rate on a decision date, take the median over the available ones and weight each available currency 1/N. Return zero weights if fewer than 5 are available. No price history is needed for the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dollar-carry-daniel-2017 --match yes` (or `--match no --note "..."`)

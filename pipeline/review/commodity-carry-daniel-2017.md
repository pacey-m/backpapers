# Commodity Futures Carry: Long Backwardation, Short Contango (`commodity-carry-daniel-2017`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: The Carry Trade: Risks and Drawdowns (Kent Daniel, Robert J. Hodrick, Zhongjin Lu, 2017). https://doi.org/10.1561/104.00000051
- Found by: openalex (`doi:10.1561/104.00000051#cross-sectional-futures-carry`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-sectional futures carry: The same high-minus-low carry rule applied to commodity futures (energy, metals, grains, softs, livestock): each month-end, go long the third of markets with the highest annualised roll yield and short the third with the lowest, in equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A cross-sectional high-minus-low carry rule on commodity futures can be computed directly from the engine's roll yields. It trades different markets from the G10 currency carry main entry, although the paper's abstract studies currencies only, so this is an extension of its idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's roll yield for each =F market as of the decision date; do not compute it from the back-adjusted price levels. Skip markets whose roll yield or decision-date price is NaN. Return an explicit zero weight for every market not selected, so that old positions are closed. No price lookback is needed, so the first decision can be the first month-end where at least 6 markets are eligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-carry-daniel-2017 --match yes` (or `--match no --note "..."`)

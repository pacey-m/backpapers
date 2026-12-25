# EUR-Funded G10 Carry Trade (CEE carry proxy) (`carry-eur-funded-g10-hoffmann-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Determinants of carry trades in Central and Eastern Europe (A. Hoffmann, 2012). https://doi.org/10.1080/09603107.2012.663470
- Found by: openalex (`doi:10.1080/09603107.2012.663470`); text used: open-access PDF (https://www.econstor.eu/bitstream/10419/55536/1/686074386.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core idea is that the interest-rate spread between an investment currency and a low-yield funding currency (EUR/CHF) earns carry returns. Free G10 currency pairs with interest-rate differentials can test this, using G10 currencies because CEE currencies are not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Interest-rate differential sign convention: use the engine's per-pair differential for EUR_X (base minus quote, i.e. euro minus X) and check the sign so that long EUR_X earns the euro rate and pays X's rate. s_X = -(that differential). Weights for unselected pairs are 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-eur-funded-g10-hoffmann-2012 --match yes` (or `--match no --note "..."`)

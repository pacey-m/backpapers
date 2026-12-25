# Good Carry: Mid-Rate G10 Currency Carry Excluding Extreme Currencies (`good-carry-mid-rate-g10-bekaert-2018`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Good Carry, Bad Carry (Geert Bekaert, George Panayotov, 2018). https://doi.org/10.1017/s0022109019000887
- Found by: openalex (`doi:10.1017/s0022109019000887`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes carry trades built from G10 currencies that exclude the typical extreme carry currencies. This can be implemented with G10 pairs and their interest differentials, though only the abstract is available, so the exact construction is our assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Per-currency relative rate: for X_USD pairs the currency's rate relative to USD is the pair's differential (base minus quote); for USD_X pairs it is the negative of that differential. Check the sign convention in the engine's differential data. Ties are broken alphabetically. If USD is among the selected ranks, skip that slot rather than reassigning it. Total absolute weight is at most 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review good-carry-mid-rate-g10-bekaert-2018 --match yes` (or `--match no --note "..."`)

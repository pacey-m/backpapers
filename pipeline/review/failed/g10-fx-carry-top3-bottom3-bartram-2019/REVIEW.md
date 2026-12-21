# G10 FX Carry: Long Top 3, Short Bottom 3 Against USD (`g10-fx-carry-top3-bottom3-bartram-2019`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: Navigating the Factor Zoo Around the World: An Institutional Investor Perspective (Söhnke M. Bartram, Harald Lohre, Peter F. Pope, Ananthalakshmi Ranganathan, 2021). https://doi.org/10.1007/s11573-021-01035-y
- Found by: openalex (`doi:10.1007/s11573-021-01035-y#g10-fx-carry`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11573-021-01035-y.pdf), read in memory
- One of several strategies in this paper: G10 FX carry: Rank G10 currencies against USD by interest-rate difference and go long the top three and short the bottom three, equal weight, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's FX carry factor (long the top three and short the bottom three G10 currencies against USD, ranked by interest-rate difference, rebalanced monthly) can be built directly from G10 currency pairs and the engine's interest-rate differences.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Interest-rate difference for each pair is base minus quote. Convert it to currency carry versus USD: for pairs where USD is the quote, keep the sign; for pairs where USD is the base, flip it. Then rank the nine currencies. Map each long or short currency position back to a pair weight: +0.3 on the pair if the currency is the base, -0.3 if the currency is the quote. If fewer than nine rates are available on a date, hold the previous weights, or flat if none exist. Break ties by ticker order.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review g10-fx-carry-top3-bottom3-bartram-2019 --match yes` (or `--match no --note "..."`)

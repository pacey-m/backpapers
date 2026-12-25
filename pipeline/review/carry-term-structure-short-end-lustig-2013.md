# G10 Short-Rate Currency Carry (Term-Structure Benchmark) (`carry-term-structure-short-end-lustig-2013`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Term Structure of Currency Carry Trade Risk Premia (Hanno N. Lustig, Andreas Stathopoulos, Adrien Verdelhan, 2019). https://doi.org/10.1257/aer.20180098
- Found by: openalex (`doi:10.1257/aer.20180098`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's tradable benchmark is the short-maturity currency carry trade, which can be tested with G10 currency pairs and their interest-rate differences. The long-maturity bond leg needs foreign bond yield curves that are not available, so only the money-market carry leg is implemented.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rank on the carry sign-adjusted so that higher means the foreign currency has the higher rate than USD. Use only the last available rate difference on the decision date. If fewer than 9 pairs have data, skip the rebalance and keep the current weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-term-structure-short-end-lustig-2013 --match yes` (or `--match no --note "..."`)

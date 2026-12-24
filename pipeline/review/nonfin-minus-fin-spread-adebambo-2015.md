# Nonfinancial Minus Financial Sector Spread (`nonfin-minus-fin-spread-adebambo-2015`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Anticipating the 2007–2008 Financial Crisis: Who Knew What and When Did They Know It? (Biljana N. Adebambo, Paul Brockman, Xuemin Sterling Yan, 2015). https://doi.org/10.1017/s0022109015000381
- Found by: openalex (`doi:10.1017/s0022109015000381`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says institutions and analysts favored nonfinancial over financial stocks, so we test a monthly long-nonfinancial / short-financial sector ETF spread. This is a loose proxy built from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static weights, rebalanced monthly. Long 0.0625 in each of the 8 non-financial ETFs and -0.5 in XLF. Gross exposure is 1.0, so it is well under the limit of 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review nonfin-minus-fin-spread-adebambo-2015 --match yes` (or `--match no --note "..."`)

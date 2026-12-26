# Timing Equity Factors by Their Relative Valuation (`factor-value-timing-moore-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Practical Applications of Factors Timing FactorsFactors Timing Factors Wai Lee (Howard Moore, 2017). https://doi.org/10.3905/pa.2018.5.3.245
- Found by: openalex (`doi:10.3905/pa.2018.5.3.245`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a concrete rule, timing equity factors by a value measure of each factor, which can be approximated with factor ETF prices. Only the abstract of a practitioner summary is available, so this is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 631 rows of closes: ret = p[-1] / p[-631] - 1. Require no NaN at those two points for all five ETFs, otherwise return zero weights. Break ties by the order of the instruments list (stable sort). The weights sum to zero and gross exposure is exactly 2.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-value-timing-moore-2017 --match yes` (or `--match no --note "..."`)

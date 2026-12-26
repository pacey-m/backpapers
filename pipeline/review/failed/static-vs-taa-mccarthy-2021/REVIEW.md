# Static Index Allocation Minus Tactical Allocation Funds (`static-vs-taa-mccarthy-2021`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Static Indexing Beats Tactical Asset Allocation (Joseph McCarthy, Edward Tower, 2021). https://doi.org/10.3905/jii.2021.1.100
- Found by: openalex (`doi:10.3905/jii.2021.1.100`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's finding, that tactical allocation funds lag static index portfolios of the same style, can be tested as a long-short spread between a static index allocation ETF and tactical allocation ETFs. Only the abstract is available, so this is a loose proxy with our own fund choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last available close on the decision date to decide availability (non-NaN on that date). No warm-up is needed beyond one price per ticker. The weights are constant: AOR +1.0, GAL -0.5, GMOM -0.5, so the sum of absolute weights is exactly 2.0 and must not exceed it through rounding.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review static-vs-taa-mccarthy-2021 --match yes` (or `--match no --note "..."`)

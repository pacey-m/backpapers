# State-Dependent Macro Factor Tilts Across Four Asset Classes (`macrotilt-dibonaventura-2024`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: How Do Macro-Financial Factors Influence Asset Classes' Performance? An Empirical Analysis (Luca Di Bonaventura, Riccardo Morini, 2024). https://doi.org/10.21203/rs.3.rs-5431562/v1
- Found by: openalex (`doi:10.21203/rs.3.rs-5431562/v1`); text used: open-access PDF (https://www.researchsquare.com/article/rs-5431562/latest.pdf), read in memory, references and proofs removed (3,607 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper proposes macro-based tactical over- and underweights that depend on each factor's current level and direction of change. Four of its six factors can be approximated from free daily prices and yields, so a low-confidence proxy can be tested with an explicit rule for forecasting direction.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Forward-fill each signal series within the window before taking month-end values, because ^MOVE and ^IRX can have gaps. The decision date counts as the latest month-end. Drop month-ends where any of the five signals is missing, then compute z-scores, percentiles (numpy default linear interpolation) and differences. 'Nine month-ends earlier' means index -10 of the monthly series. Use a population or sample standard deviation consistently (sample, ddof=1). If a traded ETF has no price on the decision date, give it weight 0. ^IRX values are yield levels, so use differences and never ratios.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macrotilt-dibonaventura-2024 --match yes` (or `--match no --note "..."`)

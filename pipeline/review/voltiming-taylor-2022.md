# Volatility Timing of the Stock Market, Hedged Against Static Exposure (`voltiming-taylor-2022`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Determinants of Volatility Timing Performance (Nick J. Taylor, 2022). https://doi.org/10.1093/jjfinec/nbac002
- Found by: openalex (`doi:10.1093/jjfinec/nbac002`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Volatility timing needs only past daily returns to forecast variance, so it can be tested with daily futures prices. Only the abstract is available, so the forecast, scaling and leverage limit are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
505 closing prices are needed for 504 returns. Drop missing values before computing returns. The weight is (min(var504 / var21, 2.0) - 1.0). Return it at every month-end decision.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review voltiming-taylor-2022 --match yes` (or `--match no --note "..."`)

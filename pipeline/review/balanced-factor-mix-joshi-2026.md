# Balanced Momentum, Quality and Low Volatility Factor Mix (`balanced-factor-mix-joshi-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Factor Portfolio Construction Across the Nifty 500 and BSE 500 Universes - a comparative study (Joshi Ajay, 2026). https://doi.org/10.5281/zenodo.25591177
- Found by: openalex (`doi:10.5281/zenodo.25591177`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract names a concrete Momentum, Quality and Low Volatility factor mix, which can be tested with long-running US factor ETFs. It is a loose proxy, because the paper uses Indian factor indices and the weights are not given.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return weights of 1/3 for each of MTUM, QUAL and USMV on every monthly call, with no lookback needed. All three ETFs have traded since 2013, so the backtest can start in 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review balanced-factor-mix-joshi-2026 --match yes` (or `--match no --note "..."`)

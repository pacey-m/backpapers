# Contrarian Rotation Across Four Large US Sectors (`sector-reversal-korsos-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Dirichlet Portfolio Model: Uncovering the Hidden Composition of Hedge Fund Portfolios (Laszlo Frank Korsos, 2026). https://doi.org/10.48550/arxiv.2612.37082
- Found by: openalex (`arxiv:2612.37082`); text used: arXiv HTML (https://arxiv.org/html/2612.37082), references and proofs removed (11,374 characters), cut to the first 200,000 of 201,027 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main hedge fund replication needs a hedge fund index, but its model trading example is a clear contrarian rule on four S&P 500 sectors that daily ETF prices can test. The long-short tilt of that rule is described here, and replication with a fund proxy is listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use R_i = sum of the last 30 values of pct_change (not the compounded 30-day return). Require 31 non-missing closes for all four tickers. Return full target weights on every daily call, including the first. Treat a sum of absolute tilts below 1e-12 as zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sector-reversal-korsos-2026 --match yes` (or `--match no --note "..."`)

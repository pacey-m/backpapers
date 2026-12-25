# Low-Carbon Minus Broad Emerging Market Equities (`low-carbon-em-matallin-2025`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Low‐Carbon Transition and Active Management: Evidence From Emerging Market Funds (Juan Carlos Matallín‐Sáez, Amparo Soler‐Domínguez, Diego Víctor de Mingo‐López, 2025). https://doi.org/10.1111/beer.70015
- Found by: openalex (`doi:10.1111/beer.70015`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/beer.70015)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's low-carbon result can be loosely tested as a spread between a fossil-fuel-free emerging market ETF and the matching broad emerging market ETF. The fund-level carbon scores and activity measures cannot be reproduced, so this is a low-confidence proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
No lookback is needed. EEMX has prices from late 2016, so the backtest can start in January 2018; the first position is set at the first month-end decision available. EEMX is thinly traded and may have days with unchanged or missing prices: use the latest close available up to the decision date, and return zero weights only if a ticker has no price history yet. The weights +1 and -1 give a gross exposure of exactly 2, the engine's limit, so do not exceed it through rounding.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review low-carbon-em-matallin-2025 --match yes` (or `--match no --note "..."`)

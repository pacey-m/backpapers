# Low-Volatility Decile Spread (Proxy for Profitability-Scaled Volatility) (`low-vol-scaled-tulsyan-2026`)

- Outcome: **published** on 2026-12-05 (AI-generated, unverified)
- Paper: Profitability-Adjusted Volatility and the Low-Risk Effect: Insights from Indian Markets (Divya Prakash Tulsyan, 2026). https://doi.org/10.5281/zenodo.18154702
- Found by: openalex (`doi:10.5281/zenodo.18154702`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's signal divides volatility by (1 + net profit margin), and the profit margin is accounting data we cannot get. The volatility part, which the abstract says drives a persistent low-minus-high return spread, can be computed from prices alone. So we test a plain low-volatility decile long-short on S&P 500 members as a loose, low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pct_change on the member price panel. Take the last 252 returns ending on the decision date and count the non-NaN returns per stock, requiring at least 200; use the std with ddof=1. If fewer than 20 stocks are eligible (which should not happen), return zero weights. Break volatility ties by ticker order so results are deterministic. Decile size is floor(N/10), and the long and short legs have the same count. The first decision needs about 253 sessions of history; prices start in 2016, so the first trade should fall around early 2017 or 2018 depending on the warm-up.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review low-vol-scaled-tulsyan-2026 --match yes` (or `--match no --note "..."`)

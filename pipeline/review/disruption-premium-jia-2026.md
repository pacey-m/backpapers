# Disruption Premium: Short Bitcoin-Sensitive Stocks (`disruption-premium-jia-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Identifying the Disruption Premium: Evidencing the Role of Retail Investor Biases in the Chinese Market (Boxiang Jia, John W. Goodell, Dehua Shen, 2026). https://doi.org/10.1111/jifm.70023
- Found by: openalex (`doi:10.1111/jifm.70023`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is each stock's sensitivity to bitcoin returns, which daily prices can provide. Chinese A-shares are not available, so the long-short sort is tested on S&P 500 members with GBTC as the bitcoin series, as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
GBTC is signal-only: its weight must always be 0, and it must be excluded from the member columns used for the market average and the ranking. Do not forward-fill missing prices when computing returns. Break ties in b_btc by ticker name so the result is deterministic. The long and short sides each hold n names at 1/n, so gross exposure is exactly 2; guard against floating-point sums slightly above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review disruption-premium-jia-2026 --match yes` (or `--match no --note "..."`)

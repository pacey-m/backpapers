# US Size Premium Proxy: Long Russell 2000, Short S&P 500 (`smb-etf-proxy-ding-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Post-Publication Decay of Classic Asset-Pricing Factors: An Updated International Replication through 2026 (铭扬 丁, 2026). https://doi.org/10.5281/zenodo.24852975
- Found by: openalex (`doi:10.5281/zenodo.24852975#size-factor-proxy-small-minus-big`); text used: abstract only (no open full text)
- One of several strategies in this paper: Size factor proxy (small minus big): Each month, hold a dollar-neutral long IWM / short SPY position as an ETF proxy for SMB. The paper finds this factor is insignificant or negative in 2016-2026.
- Model: claude-opus-5-5
- Decision: replicate. The size factor (small minus big) can be approximated with free daily prices as a dollar-neutral long small-cap ETF / short large-cap ETF spread. It is a different signal and different instruments from the library's momentum (WML) entry for this paper. The test is a loose proxy and is built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
This is a static long-short with no signal: return {'IWM': 1.0, 'SPY': -1.0} at every monthly rebalance, including the first decision date. No lookback is needed beyond having a price for both tickers on the decision date. If either price is missing on a date, return no change.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review smb-etf-proxy-ding-2026 --match yes` (or `--match no --note "..."`)

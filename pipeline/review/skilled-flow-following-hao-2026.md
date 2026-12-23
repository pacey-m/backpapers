# Flow-Following Strategy on Skilled Institutional Traders (`skilled-flow-following-hao-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Intraday Forecasting Ability and Liquidity Provision of Institutional Traders (Xinlei Hao, Jiajun Guo, Jussi Keppo, Xianhua Peng, 2026). https://arxiv.org/abs/2610.31141
- Found by: arxiv (`arxiv:2610.31141`); text used: arXiv HTML (https://arxiv.org/html/2610.31141), cut to the first 200,000 of 308,959 characters
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the identified institutional traders' execution flows, built from exchange-level limit order book data with trader identities, trading capacity and liquidity roles. No free daily price series can provide this, even approximately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports annualised Sharpe ratios of 16 to 63 for strategies 1 and 3 before costs (Table 11, Stock-1 and Stock-2, horizons from 1 s to 2 min). These come from a 5-day, 5-stock sample, so we leave the field null.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review skilled-flow-following-hao-2026 --match yes` (or `--match no --note "..."`)

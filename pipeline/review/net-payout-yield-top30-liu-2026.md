# Top-30 Net Payout Yield Portfolio (U.S., Korea, Hong Kong) (`net-payout-yield-top30-liu-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Does Net Payout Yield Earn Alpha Beyond Known Factors? Pre-Registered Evidence from the U.S., Korea and Hong Kong (Zhiyang Liu, Zining Wang, 2026). https://doi.org/10.2139/ssrn.7754440
- Found by: ssrn (`doi:10.2139/ssrn.7754440`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is net payout yield: dividends plus share repurchases minus share issuance, after tax. It needs per-share dividend and shares-outstanding (or cash-flow statement) data that adjusted daily closing prices cannot provide. The paper's strongest results are also in Korea and Hong Kong, whose stocks are outside the engine's universe.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review net-payout-yield-top30-liu-2026 --match yes` (or `--match no --note "..."`)

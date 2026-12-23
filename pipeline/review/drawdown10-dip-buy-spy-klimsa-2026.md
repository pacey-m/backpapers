# Buy SPY at 10% Drawdown, Exit at New High (`drawdown10-dip-buy-spy-klimsa-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Buying the Dip versus Holding and Trend Following: Evidence from the S&P 500, 1999-2026 (Jan Klimša, 2026). https://doi.org/10.2139/ssrn.7813878
- Found by: ssrn (`doi:10.2139/ssrn.7813878#10-drawdown-dip-buy-on-spy`); text used: abstract only (no open full text)
- One of several strategies in this paper: 10% drawdown dip buy on SPY: Buy SPY when it closes 10% below its running high and sell when it makes a new high; cash otherwise; daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The 10% drawdown dip-buy rule is fully specified by the abstract and can be run on SPY daily closes. Its signal (drawdown from the running high) differs from the RSI(2) and VIX>30 dip rules already in the library, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Stateless implementation: from the window of SPY closes, compute cummax; locate the last index where close == cummax; H = cummax at that index; if min(close[idx:]) <= 0.9*H return weight 1 else 0. At the very first window days the cummax starts from the window start. Use a small tolerance for the equality check.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review drawdown10-dip-buy-spy-klimsa-2026 --match yes` (or `--match no --note "..."`)

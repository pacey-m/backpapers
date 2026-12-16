# Buffered Cross-Sectional Momentum Long-Short (low turnover) (`buffered-momentum-ls-randive-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: From Close to Open: Execution Timing and Turnover in a Machine Learning Backtest of Indian Equities (Parth Randive, 2026). https://doi.org/10.5281/zenodo.25118384
- Found by: openalex (`doi:10.5281/zenodo.25118384`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's headline ML ranking cannot be rebuilt from the abstract, and its stocks are Indian equities. The abstract does describe a post-hoc low-turnover buffered momentum portfolio, which can be approximated as a market-neutral long-short strategy on point-in-time S&P 500 members using daily closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep state of the prior target weights (or read current positions) to apply the buffer. On the first day, start with just the entry-zone names (top and bottom decile). Percentile = rank/(N-1). Require at least 252 sessions of history for a stock, else skip it. Use at most about 500 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review buffered-momentum-ls-randive-2026 --match yes` (or `--match no --note "..."`)

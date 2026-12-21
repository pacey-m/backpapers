# Lottery Anomaly Among Capital-Loss Stocks (MAX Long-Short) (`lottery-loss-state-ls-an-2019`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Lottery-Related Anomalies: The Role of Reference-Dependent Preferences (Li An, Huijun Wang, Wang Jian, Jianfeng Yu, 2019). https://doi.org/10.1287/mnsc.2018.3205
- Found by: openalex (`doi:10.1287/mnsc.2018.3205`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a state-dependent lottery anomaly: it is strong among stocks trading at a capital loss. That can be approximated with prices alone, using the maximum daily return as the lottery measure and price against its trailing average as the reference-price proxy, on S&P 500 stocks.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the history window ending on the decision date. Drop stocks with NaN in the last 250 closes. Quintile size is floor(n/5) of the loss-state stocks, at least 1. Return an empty or zero-weight portfolio if the loss-state count is below 50.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lottery-loss-state-ls-an-2019 --match yes` (or `--match no --note "..."`)

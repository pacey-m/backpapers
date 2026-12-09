# Volatility-Targeted Equal-Weight Crypto Basket (`crypto-voltarget-basket-zeko-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Building the Bar Before the Model: A Pre-Registered Evaluation of a Retail Crypto Strategy (Vincent Zeko, 2026). https://doi.org/10.5281/zenodo.24807842
- Found by: openalex (`doi:10.5281/zenodo.24807842#crypto-volatility-targeted-exposure`); text used: open-access PDF (https://zenodo.org/records/24807843/files/Building%20the%20Bar%20Before%20the%20Model%20A%20Pre-Registered%20Evaluation%20of%20a%20Retail%20Crypto%20Strategy.pdf), read in memory
- One of several strategies in this paper: Crypto volatility-targeted exposure: Scale exposure to a crypto basket or BTC inversely to recent realized volatility: hold less when recent volatility is high and more when it is low, compared with constant exposure.
- Model: claude-opus-5-5
- Decision: replicate. The paper's allocation program cuts crypto exposure when recent volatility is high and raises it when volatility is low. This needs only daily coin prices, so it can be built on a basket of Yahoo crypto pairs. It is distinct from the library's squeeze-breakout and top-5 momentum entries for this paper because it times the whole basket's exposure rather than selecting coins or trading entry signals.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pct_change on closes for daily returns. For each eligible coin, require 31 non-NaN closes ending on the decision date. Average returns across eligible coins day by day, with no compounding of weights within the window. If fewer than 2 eligible coins exist, or realised volatility is zero or NaN, return all-zero weights. Weights for non-eligible tickers are 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-voltarget-basket-zeko-2026 --match yes` (or `--match no --note "..."`)

# US-Lead Spillover into Asia-Pacific Country ETFs (`us-lead-asia-basket-spillover-fatima-2018`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Asymmetric impact of shocks on Islamic stock indices: a cross country analysis (Anum Fatima, Abdul Rashid, Atiquzzafar Khan, 2018). https://doi.org/10.1108/jima-04-2017-0043
- Found by: openalex (`doi:10.1108/jima-04-2017-0043#us-lead-spillover-country-etfs`); text used: abstract only (no open full text)
- One of several strategies in this paper: US-lead spillover country ETFs: Using the paper's finding of positive return spillover across markets: at each daily close, if SPY's return that day exceeds +0.5%, go long an equal-weight basket of Asia-Pacific country ETFs (EWJ, EWH, EWS, EWY, EWT, EWA) for the next session; if it falls below -0.5%, short the same basket; otherwise stay flat. Rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's positive cross-market return spillover can be tested as a daily rule that trades an Asia-Pacific country ETF basket on the sign of a large SPY move. It uses a different signal and instruments from the paper's main volatility-asymmetry entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY must have weight 0 always. Compute weights from the last two SPY closes in the history window. Return zero weights on days without a signal (not 'no change'). The first decision date needs at least 2 SPY closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review us-lead-asia-basket-spillover-fatima-2018 --match yes` (or `--match no --note "..."`)

# +30% Profit-Target Full Exit with Drawdown Re-entry (`parabolic-trim-dd-rebuy-qqq-chen-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Decoupling Take-Profit, Reset Rules, and Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging (Cheng-An Chen, 2026). https://doi.org/10.5281/zenodo.25409579
- Found by: openalex (`doi:10.5281/zenodo.25409579#30-profit-target-full-exit-with-drawdown-re-entry`); text used: full text (https://zenodo.org/records/25409580/files/Decoupling%20Take-Profit,%20Reset%20Rules,%20and%20Reinvestment%20Anchors%20in%20Long-Horizon%20ETF%20Dollar-Cost%20Averaging.pdf), read in memory, references and proofs removed (1,469 characters)
- One of several strategies in this paper: +30% profit-target full exit with drawdown re-entry: Sell the whole position once it is 30% above its reference cost, hold cash, and buy back when the price is 20% below its 252-day high (daily; the paper's Study 3 on Taiwan broad-market and technology or semiconductor ETFs, with US proxies such as EWT and SOXX). The paper reports it as losing to never selling.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's Study 3 defines this rule (S4: sell 100% at +30%, wait in cash, rebuy at a 20% drawdown from the 252-day high), and it needs only daily closes. The Taiwan ETFs are replaced by US-listed proxies and the monthly contributions are dropped.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.4, Study 3); our own choice: equal 50% sleeves combined into one portfolio; the US proxies
- Rule 2: our own choice: initial purchase at the first decision date
- Rule 3: found in the paper (Section 1.2, RQ4); our own choice: reference cost taken as the single entry price
- Rule 4: found in the paper (Section 3.3, Study 1 definitions)
- Rule 5: found in the paper (Table 9 caption, p. 9); our own choice: 100% redeployment of the sleeve's cash
- Rule 6: found in the paper (Section 3.3, Study 3); our own choice: guard implemented as a fresh crossing of -20%
- Rule 7: found in the paper (Section 3.3, Study 3)

## Notes from extraction to coding
Treat each ETF separately. A sleeve needs to know whether it has ever been bought: buy unconditionally only the first time, and after that only on the crossing condition (keep a per-ETF flag, or equivalent). The entry price is the engine's recorded entry price of the current position. The drawdown crossing compares today's 252-session drawdown with yesterday's, each with its own trailing window. If fewer than 252 closes exist, use those available. Return 'no change' on days when neither sleeve has a signal. When one sleeve trades, leave the other at its current drifted weight if the engine exposes it, otherwise at 0.5 if held and 0 if not. A newly bought sleeve gets min(0.5, 1 minus the other sleeve's current weight). While an order is pending (decided but not yet filled), do not issue a contradicting order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review parabolic-trim-dd-rebuy-qqq-chen-2026 --match yes` (or `--match no --note "..."`)

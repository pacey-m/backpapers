# Sell Everything at +30%, Rebuy after a 20% Drawdown (Taiwan and Semiconductor ETFs) (`profit-target-full-exit-chen-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Decoupling Take-Profit, Reset Rules, and Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging (Cheng-An Chen, 2026). https://doi.org/10.5281/zenodo.25409579
- Found by: openalex (`doi:10.5281/zenodo.25409579#30-profit-target-full-exit-with-drawdown-re-entry`); text used: full text (https://zenodo.org/records/25409580/files/Decoupling%20Take-Profit,%20Reset%20Rules,%20and%20Reinvestment%20Anchors%20in%20Long-Horizon%20ETF%20Dollar-Cost%20Averaging.pdf), read in memory, references and proofs removed (1,469 characters)
- One of several strategies in this paper: +30% profit-target full exit with drawdown re-entry: Sell the whole position once it is 30% above its reference cost, hold cash, and buy back when the price is 20% below its 252-day high (daily; the paper's Study 3 on Taiwan broad-market and technology or semiconductor ETFs, with US proxies such as EWT and SOXX). The paper reports it as losing to never selling.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Study 3 defines and tests a full exit at +30% that keeps the monthly savings plan running and rebuys at a 20% drawdown, and it needs only daily closes, with EWT and SOXX holding much the same things as two of the paper's ETFs. It holds substantial cash on a different signal from the spike-trim entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3, Study 3); our own choice: EWT and SOXX as stand-ins, two 50% sleeves, and expressing the account as an invested fraction
- Rule 2: found in the paper (Section 3.2); our own choice: the 2015 start of the account
- Rule 3: found in the paper (Section 3.2); our own choice: 1 unit as the deposit size
- Rule 4: found in the paper (Section 3.3, Study 3)
- Rule 5: found in the paper (Section 4.4, Table 9 caption); our own choice: redeploying all cash and adding the cash spent to the cost basis
- Rule 6: found in the paper (Section 3.3, Study 3); our own choice: the block lasts until the drawdown has recovered above -20%
- Rule 7: found in the paper (Section 3.3, Study 3); our own choice: one sale or buyback per session and execution at the next close
- Rule 8: our own choice: when target weights are resent to the engine

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules build S4, which parks deposits while out. The paper calls S4 a wait-phase control; S3, which keeps investing monthly deposits after the full sale, is the main full exit. Build S3: deposits buy shares while out, the +30% test still applies, and sleeve weight follows invested value/(invested value+cash). (the paper: "except wait-phase control S4, which parks new contributions in cash")
- The rules give virtual idle cash no return. The paper credits 1.50% a year on the cash pool. The virtual account can apply this daily at (1.015)^(1/252)-1, even though actual portfolio cash earns nothing; it affects redeployed amounts, cost blending and S3 weights. (the paper: "idle cash-pool yield rf = 1.50% per annum")

## Notes from extraction to coding
Rebuild each sleeve's virtual account from the first available price on every call (deterministic, no stored state), processing sessions in order. Within a session: (1) grow the cash carried from the previous session by one day of interest; (2) apply the monthly deposit if due, always buying shares; (3) if the guard is active and drawdown > -0.20, clear it; (4) if shares > 0 and gain >= 0.30, sell all, and set the guard if drawdown <= -0.20; (5) otherwise, if cash > 0, not blocked and drawdown <= -0.20, invest all cash. The deposit is due on the first session of each month whose day of month is 15 or later. A sleeve with no shares and no cash (before the first deposit) has target weight 0.5. A sleeve with cash and no shares has weight 0. Record for each session whether it had a sale, a buyback, or a deposit while cash > 0, and send weights only on such a day for either sleeve, or on the first backtest decision. Between those days actual weights drift with prices, much as the virtual account's invested fraction does. Adjusted-price rescaling does not affect the gain, drawdown or invested-fraction values.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review profit-target-full-exit-chen-2026 --match yes` (or `--match no --note "..."`)

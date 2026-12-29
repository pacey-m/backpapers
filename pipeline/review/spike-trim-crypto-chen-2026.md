# Spike Trim and Drawdown Re-entry on Bitcoin and Ether (`spike-trim-crypto-chen-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Decoupling Take-Profit, Reset Rules, and Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging (Cheng-An Chen, 2026). https://doi.org/10.5281/zenodo.25409579
- Found by: openalex (`doi:10.5281/zenodo.25409579#spike-trim-and-drawdown-re-entry-on-crypto`); text used: full text (https://zenodo.org/records/25409580/files/Decoupling%20Take-Profit,%20Reset%20Rules,%20and%20Reinvestment%20Anchors%20in%20Long-Horizon%20ETF%20Dollar-Cost%20Averaging.pdf), read in memory, references and proofs removed (1,469 characters)
- One of several strategies in this paper: Spike trim and drawdown re-entry on crypto: The same daily rule (trim gains at 10%, 18% and 28% above the 20-day average, cash capped at 15%, staged re-buying 15%, 25% and 35% below the one-year high) applied to BTC-USD and ETH-USD, where such spikes and drawdowns are far more frequent.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's recommended overlay (MA20 spike trim with a 15% cash cap and staged re-buying on drawdowns from the 252-day high) needs only daily closes, so it can be applied unchanged in its signals to BTC-USD and ETH-USD. The engine has no new cash inflows, so the monthly-investment account behind it is rebuilt inside the code.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.539, annual return: None, annual vol: None
- Where: Table 5 (Study 2B), row Classic (-15/-25/-35), peak_dd anchor: 0050.TW monthly investing with the MA20 trim, 2007-2026, time-weighted Sharpe with a 1.5% risk-free rate. The paper reports no crypto result.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: BTC-USD and ETH-USD as instruments, with equal 50% sleeves
- Rule 2: found in the paper (Section 3.2); our own choice: Rebuilding the account over a rolling window of at most 448 days
- Rule 3: found in the paper (Section 3.2); our own choice: Investment on the first replayed day; calendar 15th on a seven-day market
- Rule 4: found in the paper (Section 3.3, Study 1)
- Rule 5: found in the paper (Section 3.3, Study 2)
- Rule 6: found in the paper (Section 3.3, Study 2); our own choice: Choosing the highest unused tier and marking lower ones as used
- Rule 7: found in the paper (Section 3.3, Study 2); our own choice: Proportional reduction of cost basis on a sale
- Rule 8: found in the paper (Table 5 note); our own choice: Using only the deepest tier reached
- Rule 9: found in the paper (Section 2.3); our own choice: Separate cooldown per side and a cap of one trade per side per month
- Rule 10: found in the paper (Figure 1 caption); our own choice: Converting the account to portfolio weights and the days on which weights are reset

## Notes from extraction to coding
Keep the function stateless: recompute both replays from the price window on every call. 'Days' are rows of the crypto calendar. The replay covers the last min(448, number of days with at least 252 closes) days. Within one replayed day, do in order: monthly investment, indicators, ladder reset, sale, buy-back. A sale and a buy-back on the same day are practically impossible but need no special handling. Measure the 21-day cooldown as current day index minus last trade index >= 21. 'First decision' can be detected by having no open positions while a target weight is positive. ETH-USD history starts on 2017-11-09, so it joins only once it has 252 closes. Until then its sleeve stays in cash, and the engine may start the backtest later.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review spike-trim-crypto-chen-2026 --match yes` (or `--match no --note "..."`)

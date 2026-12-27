# Crypto Round-Number Break Continuation (Hourly) (`round-number-break-macharia-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: The Merchant's Ledger of the Market: What One Caravan, Two Machines and Four Million Tests Learned About Price, Crowds and Time (Derrick Macharia, 2026). https://doi.org/10.5281/zenodo.25613656
- Found by: openalex (`doi:10.5281/zenodo.25613656#crypto-round-number-break-continuation`); text used: open-access PDF (https://zenodo.org/records/25613657/files/The_Merchants_Ledger_of_the_Market_v1.0.pdf), read in memory, references and proofs removed (2,241 characters)
- One of several strategies in this paper: Crypto round-number break continuation: Intraday on BTC-USD, ETH-USD and LTC-USD: when price breaks up through a prominent round dollar level go long, and when it breaks down go short, holding a few hours at most. Round levels are read from the unadjusted coin price, following the paper's finding that price is pushed onward at and just beyond them.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal (price breaking through a round dollar level) needs only intraday prices of BTC, ETH and LTC, which the engine has. It is a short-horizon breakout rule, distinct from the paper's main strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision times: "01:00" to "23:00" plus "close", with 60-minute bars (24 decisions a day). The logic is stateless: at each decision, recompute the breaks on the last four completed bars from the bar history (at least 29 bars are needed: 4 signal bars, 24 earlier bars for the first of them, and its previous close). Do not rely on entry times. 'Previous 24 bars' means the 24 preceding rows of hourly bars. If any of the bars needed for a coin is missing or NaN, treat that bar as having no break. Guard against floating-point error in floor and ceil when S is below 1 or the close lies exactly on a level (for example round C/S to 9 decimals before floor or ceil). A single bar cannot normally give both an up and a down break; if it does, treat it as no break. Return 'no change' when the sign vector of the desired positions equals that of the current positions, so that drift is not rebalanced every hour. When any sign changes, return the full target vector.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review round-number-break-macharia-2026 --match yes` (or `--match no --note "..."`)

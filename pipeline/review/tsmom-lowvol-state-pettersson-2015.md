# Time-Series Momentum in Low-Volatility States (Index Futures) (`tsmom-lowvol-state-pettersson-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Essays on Momentum and Risk (John Pettersson, 2015). http://hdl.handle.net/10138/155628
- Found by: openalex (`title:essays on momentum and risk#time-series-momentum-in-low-volatility-states-equity-index-f`); text used: full text (https://helda.helsinki.fi/server/api/core/bitstreams/f1f32888-d604-41a7-9b14-d319c20148c0/content), read in memory, references and proofs removed (10,860 characters)
- One of several strategies in this paper: Time-series momentum in low-volatility states (equity index futures): Essay 2: go long or short each equity index future on the sign of its past return, sized by inverse ex-ante volatility, opening new positions only when that volatility is below its 120-day average. The paper uses 26 international index futures with daily and monthly versions; only the US ones (ES, NQ, YM) are available to us.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Essay 2 states and tests a time-series momentum portfolio on equity index futures that opens positions only in low-volatility states, and its signal can be built from daily futures prices apart from a small T-bill adjustment. Only the three US index futures among the paper's 26 markets are available, so the paper's diversified portfolio is not reproduced and this is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0728, annual vol: 0.0974
- Where: Essay 2, Table 3, Panel A, 'Low Volatility' row: 24-day evaluation and holding periods, 40%/volatility position sizes, 120-day volatility state, daily data on 26 equity index futures, before trading costs. Our version is sized at 10%, so its return and volatility are not on the same scale. No annualised Sharpe ratio is given for this specification.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Essay 2, Section 2, Data and Preliminaries); our own choice: Only ES, NQ and YM of the paper's 26 markets; the engine's roll rule.
- Rule 2: found in the paper (Essay 2, Section 2.1, Volatility Estimation); our own choice: Minimum of 60 returns before an estimate is used.
- Rule 3: found in the paper (Essay 2, Section 4.2); our own choice: The 120 values include the current day.
- Rule 4: found in the paper (Essay 2, Section 4.1 and footnote 6 (24-day length from Section 4.3)); our own choice: Zero return gives no position. The T-bill rate that the paper subtracts (footnote 6) is not subtracted, because it cannot be read in a futures-only universe.
- Rule 5: found in the paper (Essay 2, Section 4.3, Economic Significance); our own choice: 10% instead of 40% to fit the engine's exposure limit; N = 3 because only three markets are available.
- Rule 6: found in the paper (Essay 2, Section 4.2)
- Rule 7: found in the paper (Essay 2, Section 4.1)
- Rule 8: our own choice: Gross exposure safeguard of 2 and idle cash.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules take the sign of the raw 24-session futures return and call omitting the T-bill rate our choice. The paper (section 4.1, footnote 6) signs positions on returns in excess of the one-month US T-bill rate. Use the 24-session return minus the T-bill return over those sessions, if the rate is readable. (the paper: "If the excess return during the evaluation period is positive (negative)")

## Notes from extraction to coding
Compute everything from the full price history on each call (stateless and deterministic). Per market, on its non-missing prices: r = p.pct_change(); vol = sqrt(261 * r.ewm(com=60, min_periods=60).var(bias=True)); avg = vol.rolling(120).mean(); low = vol < avg; sig = sign(p / p.shift(24) - 1); new = where(low, sig * 0.10 / vol / 3, 0); the target is the mean of the last 24 values of `new`. Return zero weights until all 24 of those days have a defined 120-day average. Do not re-size old vintages with today's volatility. Apply the gross safeguard of 2 after averaging. Do not subtract any interest rate from the signal and do not add a rate ticker to the universe. Futures data start in 2012, so the warm-up is complete well before 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tsmom-lowvol-state-pettersson-2015 --match yes` (or `--match no --note "..."`)

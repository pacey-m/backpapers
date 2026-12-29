# Equity ETFs: Long Overnight, Daytime Reversal (`commodity-etf-overnight-wu-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Overnight and Daytime Returns in Commodity ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing? (Zhefan Wu, Eugene Pinsky, 2026). https://doi.org/10.3390/commodities5040026
- Found by: openalex (`doi:10.3390/commodities5040026#equity-etfs-long-overnight-daytime-reversal`); text used: full text (https://www.mdpi.com/2813-2432/5/4/26/pdf), read in memory, references and proofs removed (12,500 characters)
- One of several strategies in this paper: Equity ETFs: Long Overnight, Daytime Reversal: The same session rule on US equity index ETFs (SPY, QQQ, IWM): long from close to open, then from open to close the opposite sign of the previous day's open-to-close return, equal weighted and traded at each open and close.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the Long/Reversal session rule in full (long overnight, daytime position opposite to the previous daytime return). It tests it only on commodity ETFs, and applying it unchanged to US equity index ETFs is testable with daily opens and closes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, data source and session boundaries); our own choice: The instruments SPY, QQQ and IWM and the equal one-third weighting; the paper uses commodity ETFs evaluated one by one.
- Rule 2: found in the paper (Section 3.2, overnight interval (with Section 4.1, Long rule)); our own choice: Deciding one minute before the close so the order fills at the close.
- Rule 3: found in the paper (Section 4.1, session-level position rules); our own choice: Submitting the order at the previous close so that it fills at the open.
- Rule 4: found in the paper (Section 4.1, after Equation (8))

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade SPY, QQQ and IWM as a "side strategy". The paper has no equity-ETF strategy; it applies Long/Reversal only to commodity ETFs, all US-listed and available. Trade DBA, DBB, DBC, DBE, DBO, DBP, GLD, SLV and USO, one ninth of NAV each. (the paper: "The sample consists of DBA, DBB, DBC, DBE, DBO, DBP, GLD, SLV and USO")
- The rules take each session's open and close from 1-minute intraday bars. The paper computes signals and fills from daily open and close fields, which are available. Use the daily open and close for the daytime-return sign; intraday data is neither needed nor available. (the paper: "Daily open, high, low, close, adjusted close, volume, distributions and split fields")

## Notes from extraction to coding
Use bars of one per day and two decision times each session: "close-1" (return +1/3 for all three ETFs) and "close" (return the daytime-reversal weights, which fill at the next open).

At the "close" decision, take the open and close of the current session's daily bar. Do not use the adjusted close-to-close return for the signal.

If an ETF's open or close is missing for the session, set its daytime weight to 0.

The first overnight position can be opened at the first "close-1". No warm-up is needed beyond the current session.

Return target weights at every decision, even when the sign is unchanged, so exposure is restored to one third of NAV.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-etf-overnight-wu-2026 --match yes` (or `--match no --note "..."`)

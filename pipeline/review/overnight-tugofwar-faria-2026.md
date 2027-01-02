# Overnight Long, Intraday Short in Small-Cap Growth Stocks (`overnight-tugofwar-faria-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Night Shift: Overnight Drift Anomaly in Small-Cap ETFs (Fernando Arruda de Faria, 2026). https://doi.org/10.5281/zenodo.20085878
- Found by: openalex (`doi:10.5281/zenodo.20085878`); text used: full text (https://zenodo.org/records/20085879/files/night_shift_2026.pdf), read in memory, references and proofs removed (4,405 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The checks correctly identify the paper's headline strategy (IWC, VIX percentile filter, 1.2x to 0.4x sizing), but it cannot be run: holding only overnight needs the intraday engine, which cannot read the VIX index on the same day or lagged. The paper's own market-neutral overnight-long, intraday-short rule on IWO can be copied in full, so that rule is described here and the headline is listed first among the other strategies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section IV, baseline strategies at 3 bps)
- Rule 2: found in the paper (Section IV, definition of variant V2); our own choice: Position size of 100% of NAV; decision one minute before the close so the order fills at the close.
- Rule 3: found in the paper (Section IV, definition of variant V2); our own choice: Position size of 100% of NAV.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules code failed baseline V2 (no filter, intraday short), not the main production strategy. VIX is an available daily index. Rule: long overnight only when VIX is in the bottom 50% of its trailing 252 days; otherwise flat; never short. If same-day VIX is unreadable, lag it one day. (the paper: "The entry signal is VIX closing in the bottom fifty percent")
- The rules trade IWO. The production strategy's vehicle is IWC (iShares Microcap), a US-listed ETF that can be used directly. (the paper: "The vehicle is the iShares Microcap ETF.")
- The rules use a fixed 100% weight, called our choice. The paper states the sizing: within the signal region, weight falls linearly from 1.2 at the trailing-minimum VIX to 0.4 at the 50th-percentile cutoff; zero above it. (the paper: "position size scales linearly from 1.2× of notional at the trailing-minimum VIX")

## Notes from extraction to coding
Use decision times 'close-1' and 'close'. At 'close-1' return {IWO: +1.0}; at 'close' return {IWO: -1.0}. The order from 'close-1' fills at the closing minute, and the order from 'close' fills at the next session's open. The target depends only on the decision time, so no history or warm-up is needed. Never return 'no change'. Use close-relative times so that half-day sessions work. If the first call is at 'close', going short at the next open is fine. Do not add the VIX filter, IWC or the 1.2x to 0.4x sizing: they belong to a different strategy in the paper.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overnight-tugofwar-faria-2026 --match yes` (or `--match no --note "..."`)

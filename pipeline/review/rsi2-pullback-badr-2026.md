# Two-Day RSI Pullback with the 200-Day Trend across Futures (`rsi2-pullback-badr-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Do Profitable Backtests Survive? Evidence from 325 Futures Strategy Variants Across Ten Markets (Khaled Badr, 2026). https://doi.org/10.5281/zenodo.25633414
- Found by: openalex (`doi:10.5281/zenodo.25633414#two-period-rsi-pullback-on-futures`); text used: open-access PDF (https://zenodo.org/records/25633415/files/do-profitable-backtests-survive.pdf), read in memory, references and proofs removed (3,019 characters)
- One of several strategies in this paper: Two-period RSI pullback on futures: Daily trend-filtered pullback rule across futures markets (ES=F, NQ=F, ZN=F, CL=F, GC=F, PL=F, HG=F, ZC=F, ZS=F, 6E=F, 6J=F). Buy when the 2-day RSI is very low above the 200-day average, short when it is very high below it, and exit on a short moving-average cross.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A two-day RSI pullback filtered by the 200-day trend needs only daily futures closes. The paper does not disclose its rules and tested an intraday version, so this is a low-confidence daily proxy using standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Decide each market's state from the engine's current positions (sign of the holding). Exit and entry tests use the latest close.
- The entry date the engine reports is the fill date, one session after the signal. For a held position, recompute its size from returns ending on the session before its entry date, so the size stays the same while it is open. For a new entry, use returns ending today.
- Apply the gross cap to the unscaled sizes of all positions each time a new target vector is returned.
- When any market enters, exits or reverses, return the full target vector, including the unchanged positions. Otherwise return no change.
- On the first decision, open only positions whose entry conditions hold on that day. Do not reconstruct earlier trades.
- If volatility is zero or NaN, or a market has a missing latest close, do not open a new position in it. Keep an existing one unchanged.
- All comparisons are strict.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi2-pullback-badr-2026 --match yes` (or `--match no --note "..."`)

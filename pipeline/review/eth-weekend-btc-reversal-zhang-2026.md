# Weekend Reversal of Friday's Bitcoin Move in Ether (`eth-weekend-btc-reversal-zhang-2026`)

- Outcome: **published** on 2026-12-06 (AI-generated, unverified)
- Paper: Options Flow in Spot Crypto ETFs Does Not Predict the Weekend: A Pre-Specified Null, a Contrarian Lead, and a Frozen Forward Test (Henry Zhang, 2026). https://arxiv.org/abs/2612.02319
- Found by: arxiv (`arxiv:2612.02319#weekend-reversal-of-friday-s-bitcoin-move-in-eth`); text used: arXiv HTML (https://arxiv.org/html/2612.02319)
- One of several strategies in this paper: Weekend reversal of Friday's bitcoin move in ETH: The paper's strongest weekend cells are its naive price baselines: ETH tends to reverse the sign of Friday's bitcoin and IBIT return over the weekend. A testable version would decide each Friday near 16:00 US Eastern (20:00-21:00 UTC) on intraday ETH-USD and BTC-USD bars: go short ETH-USD if BTC-USD's Friday return is positive and long if it is negative, then close the position 48 hours later or at Monday 09:00 ET. The paper treats this as a baseline and finds it insignificant after multiple-testing correction.
- Model: claude-opus-5-5
- Decision: replicate. The paper's strongest weekend cells are naive price baselines: ETH tends to reverse the sign of Friday's bitcoin and IBIT move over the weekend. This needs only intraday BTC-USD and ETH-USD prices, which the engine has. It is a price-only, weekly-horizon reversal signal, so it is distinct from the main options-flow entry, which needs licensed flow data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
US daylight-saving check from the date only: the second Sunday of March is the first Sunday on or after March 8; the first Sunday of November is the first Sunday on or after November 1. Treat Fridays from the March Sunday up to (but not including) the November Sunday as daylight time (decision at 20:00 UTC), all others as standard time (21:00 UTC). Remember the entry time (20:00 or 21:00) in the position state, and exit on the following Sunday at that same UTC time; call 'no change' at the other decision time. Use the close of the 60-minute bar ending at the decision time as the price; if the Thursday bar 24 hours earlier is missing, skip that weekend. If a position is somehow still open at the next Friday entry (e.g. missing Sunday data), close it at the first available decision time before entering again. Always keep BTC-USD at weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review eth-weekend-btc-reversal-zhang-2026 --match yes` (or `--match no --note "..."`)

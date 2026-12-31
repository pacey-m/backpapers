# 30-Week Average Breakout with 5-Day Average Exit on Futures (`weekly-breakout-impulse-futures-han-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: FHAT Technical Note 066: Impulse Duration and Post-Peak Drawdowns After Weekly Moving-Average Breakouts in 3X ETFs (韩英善, 2026). https://doi.org/10.5281/zenodo.24036762
- Found by: openalex (`doi:10.5281/zenodo.24036762#30-week-breakout-with-5-day-exit-on-futures`); text used: full text (https://zenodo.org/records/24036763/files/FHAT_TN_066.pdf), read in memory
- One of several strategies in this paper: 30-week breakout with 5-day exit on futures: Daily, long only: buy a future when its close first moves above its dynamic 30-week average and sell at the first close below its 5-day average, in equal slices. Instruments: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The note defines an impulse phase that starts with a breakout above the dynamic 30-week average and ends at the first close below the 5-day average. This can be traded as an entry and exit rule on daily futures prices, although the authors study it as an event on 3X ETFs rather than proposing it as a strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, item 2, p. 5)
- Rule 2: found in the paper (Section 2, p. 2); our own choice: The exact cross definition of the breakout day and long-only trading of it as an entry
- Rule 3: found in the paper (Section 2, p. 2); our own choice: Simple inclusive 5-day average, first checked the session after the breakout
- Rule 4: our own choice: Equal 1/11 weights, daily decisions and resetting weights only on signal days

## Notes from extraction to coding
Group sessions by calendar week (ISO, Monday to Sunday). A completed week's close is its last available session. The current partial week contributes only the close of day t, including on the week's last day. For the previous session's average, apply the same definition as of that session, so if it fell in the prior week, that week is its current week. Require at least 29 prior weeks of data before signalling.

Start flat and enter only on fresh crosses, with no catch-up for markets already above the average. A held market is tracked through the engine's position information. A market exited on day t cannot also enter on day t. If a market has no price on a day, leave its state unchanged.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekly-breakout-impulse-futures-han-2026 --match yes` (or `--match no --note "..."`)

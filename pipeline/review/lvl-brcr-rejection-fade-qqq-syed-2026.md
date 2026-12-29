# Lvl BRCR Rejection: Sweep and Reclaim of Key Daily Levels (15-Minute QQQ and SPY) (`lvl-brcr-rejection-fade-qqq-syed-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Lvl BRCR: Breakout, Retest, Continuation and Rejection at Key Daily Levels - An Original Intraday Strategy and Indicator: Definition and Multi-Timeframe Evaluation on NAS100 (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24500635
- Found by: openalex (`doi:10.5281/zenodo.24500635#key-level-rejection-fade`); text used: full text (https://zenodo.org/records/24500636/files/Syed_Lvl_BRCR_Research_Paper.pdf), read in memory, references and proofs removed (1,474 characters)
- One of several strategies in this paper: Key-level rejection fade: On QQQ 15-minute bars, fade a sweep of a key daily level: go short when a bar's high goes above a level (prior-day/2-day/3-day high or low, daily open, weekly gap edge) but the bar closes back below it, and go long in the mirror case. The stop sits beyond the sweep extreme, targets are at the next levels in the reversal direction, and all positions are flat by the close.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper fully defines a Rejection (sweep and reclaim) setup, one of its four, and reports its results separately. It can be tested on 15-minute QQQ and SPY bars with the authors' stops, targets and trade management.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, p. 5); our own choice: 15-minute timeframe among those tested, QQQ and SPY proxies, regular hours
- Rule 2: found in the paper (Abstract); our own choice: regular-hours daily open and weekly gap prices
- Rule 3: found in the paper (Section 2, p. 3); our own choice: continuous computation across sessions
- Rule 4: found in the paper (Section 2.2, Rejection); our own choice: exact arming condition, daily reset, first-bar previous close
- Rule 5: found in the paper (Section 2.2, Rejection); our own choice: counting the sweep bar as eligible
- Rule 6: found in the paper (Section 2.2, Rejection); our own choice: re-arming condition
- Rule 7: found in the paper (Section 2.2, Rejection)
- Rule 8: found in the paper (Section 2.3 Filters); our own choice: priority among simultaneous signals
- Rule 9: found in the paper (Section 2.3 Filters)
- Rule 10: found in the paper (Section 2.4)
- Rule 11: found in the paper (Section 2.4); our own choice: when the 2R target replaces or joins the furthest one
- Rule 12: found in the paper (Section 2.4); our own choice: bar-close checking and timing of the break-even stop
- Rule 13: found in the paper (Section 2.3 Filters); our own choice: closing at the 16:00 regular close
- Rule 14: found in the paper (Section 6); our own choice: cap of 1.0 per instrument

## Notes from extraction to coding
Keep state per instrument: armed setups (level id, direction, bars since sweep, running extreme), open trade (direction, E, stop, remaining targets, original weight, number of portions), trades today and used levels. Reset it all each session. Levels need the three prior complete sessions and the previous week's last close; do not trade until they exist. A week starts at its first NYSE session, even if that is not Monday. If gap levels coincide, keep them as separate ids but the 0.25R spacing removes duplicate targets.

Order on each bar:
1. Manage the open trade: stop first, then targets.
2. Update armed setups and arm new ones. A sweep bar can signal at once.
3. Apply the 2.5 ATR drop before testing for a signal.
4. Take at most one new entry. A trade that closed on this bar frees the slot for a signal on the same bar.

A setup that produces a signal is consumed whether or not the trade is taken. A trade skipped for a wide stop does not count toward the daily limit or use up the level. Return 'no change' when nothing changes, so the weight is not re-traded every bar. Half days end earlier, so use the session's actual bars and 'close-1'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lvl-brcr-rejection-fade-qqq-syed-2026 --match yes` (or `--match no --note "..."`)

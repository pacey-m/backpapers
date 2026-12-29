# 30-Week Average Breakouts in 3X ETFs with a 5-Day Average Exit (`weekly-ma-breakout-3x-etf-han-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: FHAT Technical Note 066: Impulse Duration and Post-Peak Drawdowns After Weekly Moving-Average Breakouts in 3X ETFs (韩英善, 2026). https://doi.org/10.5281/zenodo.24036762
- Found by: openalex (`doi:10.5281/zenodo.24036762`); text used: full text (https://zenodo.org/records/24036763/files/FHAT_TN_066.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is a descriptive event study that disclaims trading use, but it defines a testable start and end of an impulse (a 30-week average breakout until the first close below the 5-day average) from daily closes. Turning these into entry and exit orders is our construction, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, p. 1); our own choice: Long-only holding of each ETF; applying the exit event to UPRO and SPXU
- Rule 2: found in the paper (Section 5, item 2, p. 5)
- Rule 3: found in the paper (Section 2, p. 2); our own choice: Buying on the breakout (the paper only measures from it); exact definition of the first day above the average
- Rule 4: found in the paper (Section 2, p. 2); our own choice: Selling on this event (the paper only measures duration up to it); simple average including today; new breakout needed to re-enter
- Rule 5: our own choice: Equal 1/6 weights, cash otherwise, next-close execution

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules present a buy/sell portfolio strategy, but the paper is only a descriptive event study of breakouts, impulse duration and drawdowns. It has no entry order, exit rule, sizing or backtested returns, and disclaims trading use. The entry should be rejected as containing no strategy, not coded as the paper's main one. (the paper: "it is not a deterministic inference or a basis for trading.")

## Notes from extraction to coding
Group sessions by calendar week. The 30-week average on day t is (close_t + sum of the last close of each of the 29 weeks before t's week) / 30. For yesterday's average, apply the same formula as of yesterday (if yesterday was in the previous week, its 29 preceding weeks shift back by one). Require at least 29 completed prior weeks, otherwise no signal for that ETF. Use strict inequalities: entry needs close > average today and close <= average yesterday; exit needs close < 5-day mean.

The exit is checked on sessions after the breakout (signal) day. The position is filled one session after the signal, so a close below the 5-day average on the fill day itself should also trigger the exit. If the signal is given but not yet filled, do not lose it. The simplest deterministic approach is to rebuild each ETF's held/flat state from the price history on every call: walk forward, enter on a breakout when flat, leave on the first later close below the 5-day mean. Return new target weights (1/6 for each held ETF, 0 otherwise) only when that set differs from the previous session's set; otherwise return no change. On the first decision, output the current state if any ETF is held.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekly-ma-breakout-3x-etf-han-2026 --match yes` (or `--match no --note "..."`)

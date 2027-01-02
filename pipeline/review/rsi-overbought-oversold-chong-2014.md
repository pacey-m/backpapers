# RSI 30/70 Reversal on the Dow, Ten-Day Holding (`rsi-overbought-oversold-chong-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Revisiting the Performance of MACD and RSI Oscillators (Terence Tai‐Leung Chong, Wing-Kam Ng, Venus Khim‐Sen Liew, 2014). https://doi.org/10.3390/jrfm7010001
- Found by: openalex (`doi:10.3390/jrfm7010001`); text used: full text (https://www.mdpi.com/1911-8074/7/1/1/pdf?version=1393421986), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests RSI and MACD signal rules that need only daily closes, and reports RSI(14,30/70) as profitable on the Dow Jones Industrials, which an ETF on the same index can trade. The headline Italian and Canadian results would only be loose copies on country funds and are listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, p. 1); our own choice: Trading the index through DIA and updating once per session
- Rule 2: found in the paper (Section 2, equation (2), p. 3)
- Rule 3: found in the paper (Section 2, Rule 4, p. 4); our own choice: Treatment of an RSI value exactly at 30 or 70
- Rule 4: found in the paper (Section 2, p. 4)
- Rule 5: found in the paper (Section 2, footnote 4, p. 4); our own choice: Position size of 100% of NAV and filling at the next close
- Rule 6: found in the paper (Section 2, p. 4); our own choice: Holding cash outside the ten-session windows

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade MACD(12,26,0) on the Dow, where the paper finds no profit (Table 2A: buy minus sell −0.07%). Its main MACD result is for Canada and Italy, so trade it on the US-listed country ETFs EWC and EWI. The paper's profitable Dow rule is RSI(14,30/70), not MACD. (the paper: "rules consistently generate significant abnormal returns in the Milan Comit General")

## Notes from extraction to coding
Take one-session differences of the close; RSI = 100 * rolling(14).sum(positive part) / rolling(14).sum(absolute value). If the denominator is zero, RSI is undefined and no signal can occur on that session or the next. Drop missing closes and count sessions as rows of the remaining series. Rebuild the accepted-signal list from the whole history on every call, so no stored state is needed; the ten-session filter applies across buys and sells together. Before the first accepted signal the weight is 0. To avoid small daily re-trading of an open position, return 'no change' when the current position already has the target sign, and send a target only for entry, exit or a change of direction.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-overbought-oversold-chong-2014 --match yes` (or `--match no --note "..."`)

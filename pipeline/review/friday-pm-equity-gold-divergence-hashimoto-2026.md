# Friday Afternoon Trailing-Stop Divergence: Tighter Exits for Equities, Full Trail for Gold (`friday-pm-equity-gold-divergence-hashimoto-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: SMT Formal Verification of Quantitative Execution Invariants and the Friday Afternoon Cross-Asset Exit Divergence: Microsoft Z3 Theorem Proving, Opening Range Compression Gates, and Pre-Weekend Equity vs. Safe-Haven Gold Asymmetry (Katsutoshi Hashimoto, 2026). https://doi.org/10.2139/ssrn.7684999
- Found by: ssrn (`doi:10.2139/ssrn.7684999`); text used: full text (https://zenodo.org/records/24050440/files/Hashimoto_2026d_Lumina_Formal_Verification_Z3_Cross_Asset_Asymmetry_Whitepaper.pdf), read in memory, references and proofs removed (2,958 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main trading rule is a trailing-stop policy on breakout positions, tightened on Friday afternoons for equities but not for gold, and it can be tested with intraday bars. The entry signal, stop width, risk fraction and basket members are largely unstated, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5); our own choice: The specific ETFs and stocks, long-only positions, the 30-minute check schedule
- Rule 2: found in the paper (Section 5, Proposition 1); our own choice: The 12 members of the basket
- Rule 3: found in the paper (Section 1, contributions); our own choice: Breakout as the base entry, the 20-session volume average, no gate on gold, one entry per day
- Rule 4: found in the paper (Section 3.2, Theorem 1); our own choice: Risk fraction 0.5%, stop distance of one ATR14, 30% cap
- Rule 5: found in the paper (Section 3.2, Theorem 1); our own choice: Trigger set at exactly 0.80 and floor at entry price without slippage
- Rule 6: found in the paper (Section 4.2); our own choice: Base distance of one ATR14 and how the high-water mark is measured on bars
- Rule 7: found in the paper (Section 1, contributions)
- Rule 8: found in the paper (Algorithm 1)
- Rule 9: found in the paper (Section 4.2); our own choice: Exit only by the stop, with no time or profit exit

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade four ETFs and take the median opening range over them. The paper trades single high-beta leaders and uses a 12-name basket. S&P 500 stocks are available, so use 12 liquid high-beta semiconductor, mega-cap tech and growth stocks. ETF ranges are narrower and distort the 0.75% gate. (the paper: "spanning semiconductors, mega-cap technology, and high-liquidity growth equities")

## Notes from extraction to coding
Use 30-minute bars and build daily high, low and close from them for ATR14 (simple 14-day mean of true range). The bar stamped 09:30-10:00 is the opening bar. At each decision use only completed bars.

The 12 signal stocks enter only the median opening-range width. If a stock has no opening bar on a day (for example a ticker-history gap, such as META before its rename), take the median of those available and require at least 8; otherwise treat the day as compressed.

For each held ETF, derive M from the highs of bars completed after the entry fill, floored at the entry price. d0 is the ATR14 as of the entry day and can be recomputed from the entry date.

Detect whether the scale-in has happened by checking whether any completed bar close since entry reached entry price + 0.80 x d0; the target weight is then 1.3 x the initial weight. Otherwise keep the existing weight, without daily resizing.

Check the exit before the scale-in at each decision. If an ETF lacks 14 prior days (ATR) or 20 prior opening bars (volume), do not enter it. Friday means the calendar weekday is Friday; a Friday holiday does not move the rule to Thursday. On early-close days, skip decision times after the close.

The sum of weights is at most 5 x 0.39 = 1.95.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review friday-pm-equity-gold-divergence-hashimoto-2026 --match yes` (or `--match no --note "..."`)

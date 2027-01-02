# Close-Substitute ETF Pairs Trading (`twin-etf-pairs-verma-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Cost of Waiting When Mean Reversion Fails to Pay What Investors Capture after Execution and Costs (Ajay Kumar Verma, Shravya Barkam, 2026). https://arxiv.org/abs/2612.49486
- Found by: arxiv (`arxiv:2612.49486#close-substitute-etf-pairs`); text used: full text (https://arxiv.org/html/2612.49486), read in memory, references and proofs removed (5,041 characters)
- One of several strategies in this paper: Close-substitute ETF pairs: The same rule on pairs of funds from different sponsors covering the same segment, for example XLF against IYF, other State Street and iShares sector or index funds, gold funds and high-yield bond funds, with daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper applies its 60-day pairs rule to 'close pairs' (two funds of different sponsors for the same segment) and reports what it earned, and it can be run on daily ETF closes. Both points raised by the checks are in the paper, so the interest adjustment and a robotics pair are added; the pair list is still largely our reconstruction, so the copy is graded low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: Most of the 18 pairs' tickers (only XLF/IYF and USO/DBO are named for these) and the order within each pair
- Rule 2: found in the paper (Table 8 note, Section 7.3); our own choice: Applying the equal split of the test-pair portfolio to the close pairs
- Rule 3: found in the paper (Section 3.2); our own choice: Dividing prices by a T-bill account built from ^IRX with actual/360 accrual
- Rule 4: found in the paper (Table 2, Section 3.3); our own choice: OLS with intercept on simple returns; minimum of 250 observations
- Rule 5: found in the paper (Table 2, Section 3.3); our own choice: Current day excluded from the window; sample standard deviation
- Rule 6: found in the paper (Section 3.3)
- Rule 7: found in the paper (Section 3.3)
- Rule 8: found in the paper (Section 4.1); our own choice: One position per pair and re-entry only from the day after an exit signal

## What a second reading of the paper found
Sent back for correction before the code was written.

- Interest is omitted for all pairs. The paper includes it for the 83 later pairs: prices are adjusted for Treasury-bill interest, and rates are available. Apply this to JNK/HYG, SLV/SIVR, USO/DBO, UUP/USDU, VNQ/IYR, SMH/SOXX, ICLN/PBW and CIBR/HACK, not to the first nine pairs. (the paper: "so for the 83 pairs the interest on their difference is included")
- The theme pairs cover only semiconductors, clean energy and cybersecurity. The paper also names robotics (its Table 1 example of a close theme pair) and artificial intelligence. Add a robotics pair such as BOTZ/ROBO and an AI pair, and resize the equal slots. (the paper: "include funds for semiconductors, clean energy, cybersecurity, robotics and artificial intelligence")

## Notes from extraction to coding
- ^IRX is signal-only: its weight is always 0. Forward-fill missing values before building B. A zero or slightly negative yield is valid; if the data drop it, the forward fill covers it. The starting level of B does not matter, because it only shifts the log gap by a constant.
- Pairs do not share tickers, so each ticker's weight comes from one pair only.
- Return 'no change' on days when no pair opens or closes a position. On days with a change, return the full target vector: each open pair at its signal-day weights divided by 18, all others 0.
- Position state must be deterministic. Either keep it across calls or rebuild it by replaying the daily rule over the available history, starting in 2017 (hedge from 2015-2016), so positions opened before 2018 are carried in correctly.
- Each pair starts trading on its own once it has enough history. BOTZ/ROBO has too few returns for a 2017 hedge and enough for 2018 (BOTZ from September 2016); it must not delay the other pairs or the backtest start. Its slot stays in cash until then.
- For the hedge, use only days on which both funds have prices. If a pair has fewer than 250 return observations in the two-year window, fewer than 60 prior gap values, or a missing price today, open nothing and keep any existing position.
- The gap window for an open position is recomputed with that position's h, including days from the previous year.
- A score of exactly +2 or -2 does not trigger an entry. A zero standard deviation means no signal.
- Adjusted-price rescaling only shifts the log gap by a constant, so the score is unaffected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review twin-etf-pairs-verma-2026 --match yes` (or `--match no --note "..."`)

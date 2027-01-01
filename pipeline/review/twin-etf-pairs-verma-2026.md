# Twin-ETF Pairs Trading: Close Substitutes from Different Sponsors (`twin-etf-pairs-verma-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Cost of Waiting When Mean Reversion Fails to Pay What Investors Capture after Execution and Costs (Ajay Kumar Verma, Shravya Barkam, 2026). https://arxiv.org/abs/2612.49486
- Found by: arxiv (`arxiv:2612.49486#close-substitute-etf-pairs`); text used: full text (https://arxiv.org/html/2612.49486), read in memory, references and proofs removed (5,041 characters)
- One of several strategies in this paper: Close-substitute ETF pairs: The same rule on pairs of funds from different sponsors covering the same segment, for example XLF against IYF, other State Street and iShares sector or index funds, gold funds and high-yield bond funds, with daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only adjusted daily closes of liquid US-listed ETFs. Pairing near-identical funds from different sponsors trades different instruments and much narrower gaps than the sector-industry and Bitcoin-altcoin entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 3, note b, with Section 3.2); our own choice: Which six sectors and which high-yield funds are traded, the tickers of the unnamed pairs, and the order within a pair
- Rule 2: found in the paper (Table 2, Hedge); our own choice: Intercept, simple returns and use of the visible part of the two years
- Rule 3: found in the paper (Section 3.3, after Equation (2)); our own choice: Sample standard deviation
- Rule 4: found in the paper (Section 3.3); our own choice: One open position per pair at a time
- Rule 5: found in the paper (Section 7.3, note to Table 8); our own choice: Applying equal slices to the 10 close pairs
- Rule 6: found in the paper (Section 3.3); our own choice: No year-end close
- Rule 7: found in the paper (Section 4.1); our own choice: Keeping the traded weights on that hedge across a year boundary
- Rule 8: found in the paper (Section 3.3); our own choice: Returning no change on sessions without an entry or exit

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade eleven equity pairs, nine of them sector pairs. The paper has only eight close U.S. equity pairs: S&P 500, MidCap 400 and six sectors. Keep the sectors matching the test pairs (XLE, XLB, XLF, XLV, XLK, XLY) and drop at least XLI/IYJ, XLP/IYK and XLU/IDU. (the paper: "The first nine close pairs without the two gold funds.")

## Notes from extraction to coding
Pair state (flat, long first or short first, and the signal date) must be rebuilt deterministically or tracked from the current positions and their entry dates. The signal day is the session before the entry fill, and its calendar year selects h. Regression returns are those dated within the two calendar years before the signal year. Compute the 60 previous gaps with the trade's h, including sessions from before the year boundary. A pair that closes on session t cannot reopen on t; it is eligible again from the next session. Skip a pair if it lacks 60 previous sessions or has fewer than about 250 return observations for h. On the first decision, a pair may open immediately if |z| > 2. When returning target weights, include all 20 tickers, with zero for flat pairs. Do not apply any volatility scaling or stress filter.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 760 needs 6 more sessions before 2015-01-02; reduce lookback or move config.DATA_START earlier

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review twin-etf-pairs-verma-2026 --match yes` (or `--match no --note "..."`)

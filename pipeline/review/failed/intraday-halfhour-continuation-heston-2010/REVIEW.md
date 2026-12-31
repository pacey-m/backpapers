# Same Half-Hour Continuation in Bond, Commodity and Currency ETFs (Library Extension) (`intraday-halfhour-continuation-heston-2010`)

- Outcome: **failed** on 2026-12-31 (AI-generated, unverified)
- Paper: Intraday Patterns in the Cross‐section of Stock Returns (Steven L. Heston, Robert A. Korajczyk, Ronnie Sadka, 2010). https://doi.org/10.1111/j.1540-6261.2010.01573.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2010.01573.x#same-half-hour-continuation-across-asset-classes`); text used: full text (https://arxiv.org/pdf/1005.3535), read in memory, references and proofs removed (9,890 characters)
- One of several strategies in this paper: Same half-hour continuation across asset classes: Apply the previous-day same half-hour winners-minus-losers rule to non-equity US-listed ETFs (TLT, IEF, LQD, HYG, GLD, SLV, USO, UNG, DBA, DBB, UUP, FXE, FXY, FXB, FXA), trading every half-hour with nothing held overnight.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests its previous-day, same-half-hour winners-minus-losers rule on NYSE stocks only. This entry is the library's own extension, applying that rule unchanged to non-equity US-listed ETFs, and is labelled as such.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole ETF universe is the library's extension; the paper uses only NYSE stocks.
- Rule 2: found in the paper (Section I.A, p. 5)
- Rule 3: found in the paper (Section I.D, Time of Day); our own choice: Staying flat when the previous session lacked the interval.
- Rule 4: found in the paper (Section I.A, p. 7); our own choice: Rounding of the decile size, leg size of 100% of NAV, tie-break and minimum of 10 ETFs.
- Rule 5: found in the paper (Section I.C); our own choice: One-minute execution delay and setting the first interval's order at the prior close.
- Rule 6: found in the paper (Section I.A, p. 5); our own choice: Exit order placed one minute before the close.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry applies the rule to bond, commodity and currency ETFs as a side strategy of the paper. The paper tests only NYSE common stocks (Section I.A) and has no cross-asset version anywhere. The entry should be dropped or clearly relabelled as the library's own extension, not the paper's strategy.

## Notes from extraction to coding
Decision times: "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30", "15:00", "15:30", "close-1" and "close".

At clock time T (10:00 to 15:30), use the previous session's bar covering T to T+30 minutes. At "close", use the current (just finished) session's 09:30-10:00 bar (close/open - 1), because the order is for the next session.

At "close-1", return all zeros.

On early-close days, a clock decision time at or after that day's close-1 must return no change, so that it does not reopen positions or override the close decision.

Every decision returns a full target weight vector for the universe. An unchanged name simply keeps its target.

Bar labelling (start or end time) must be checked so that no bar beyond the decision time is read and the signal bar is the same clock interval as the one being traded.

Number per side: int(math.floor(0.1 * n + 0.5)), at least 1. For ties, sort by (return, ticker): losers are the first k and winners the last k.

On the first session in the data there is no previous session, so stay flat.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: FXA: no trades on 1 session(s), first 2024-06-26

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review intraday-halfhour-continuation-heston-2010 --match yes` (or `--match no --note "..."`)

# 12-Month Long-Short Time-Series Momentum on a Cross-Asset Futures Portfolio (`tsmom-futures-struck-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Time-Series Momentum: A Monte Carlo Approach (Clemens C. Struck, Enoch Cheng, 2019). https://doi.org/10.3905/jfds.2019.1.012
- Found by: openalex (`doi:10.3905/jfds.2019.1.012`); text used: full text (https://www.econstor.eu/bitstream/10419/198582/1/WP2019_06.pdf), read in memory, references and proofs removed (10,165 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define monthly long-short time-series momentum rules and report their historical results. The signal needs only past returns, and 17 of the paper's 27 futures markets are available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1, Data Description); our own choice: Restricting the paper's 27 markets to the 17 futures our data carry.
- Rule 2: found in the paper (Section 2.5, Long-Short Momentum definition)
- Rule 3: found in the paper (Section 2.5, Long-Short strategy)
- Rule 4: found in the paper (Section 2.4, Creating Generic Returns; equation (8)); our own choice: Counting only markets with a full 12-month history in N.
- Rule 5: found in the paper (Section 2.5, holding period); our own choice: Execution at the next session's close.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The universe drops the Nikkei 225 as unavailable, but CME lists a dollar-denominated Nikkei 225 future (NKD=F). The paper includes this index among its equity futures. Add NKD=F, if the engine carries it, as an 18th equally weighted market, and record that it lacks the paper's yen-to-dollar conversion. (the paper: "S&P/TSX 60, Nikkei 225, Hang Seng indices")

## Notes from extraction to coding
A 12-month return needs 13 month-end closes. Set the position to +1 if close_now / close_12_month_ends_ago > 1, else -1 (an exact zero goes short). Take month-end closes as the last available close in each calendar month up to the decision date. N counts only markets that have both closes, so leave out a market with missing history rather than giving it weight 0 inside N. Return target weights at every month-end so that drifted positions are reset. Do not add a Nikkei future (NKD=F): it is not in the engine's futures list. For reference, the paper reports only monthly (not annualised) Sharpe ratios for this specification in Table 3: 0.23 for 1989.2-2009.12, 0.00 for 2009.12-2018.12 and 0.16 for 1989.2-2018.12.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tsmom-futures-struck-2019 --match yes` (or `--match no --note "..."`)

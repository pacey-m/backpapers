# Commodity Futures Six-Month Momentum (Five Winners minus Five Losers) (`carry-momentum-commodity-bakshi-2017`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Understanding the Sources of Risk Underlying the Cross Section of Commodity Returns (Gurdip Bakshi, Xiaohui Gao, Alberto G. P. Rossi, 2017). https://doi.org/10.1287/mnsc.2017.2840
- Found by: openalex (`doi:10.1287/mnsc.2017.2840#commodity-six-month-momentum-long-short-m5`); text used: full text (https://conference.nber.org/conf_papers/f69874/f69874.pdf), read in memory, references and proofs removed (9,824 characters)
- One of several strategies in this paper: Commodity six-month momentum long-short (M5): Each month-end, rank commodity futures on their return over the previous six months, buy the five highest and short the five lowest in equal weights, and hold for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests its M5 portfolio in full: long the five commodity futures with the highest six-month return, short the five lowest, equal-weighted and rebalanced monthly. It can be computed from daily futures prices on 21 of the paper's 29 commodities.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.61, annual return: 0.1611, annual vol: 0.2628
- Where: Table 1, Panel C, strategy M5 (five winners minus five losers, six-month formation), monthly excess returns January 1970 to September 2011, before trading costs, 2013 working paper version.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data description); our own choice: Restriction to the 21 markets available to us, held in the front contract by open interest.
- Rule 2: found in the paper (Table 1 caption); our own choice: Requiring prices at both month-ends; including the latest month is our reading of 'previous six months'.
- Rule 3: found in the paper (Section 4)
- Rule 4: found in the paper (Section 4)
- Rule 5: found in the paper (Appendix A)

## Notes from extraction to coding
Take month-end closes as the last available close of each calendar month within the history passed in, using the current decision date as the latest month-end. The signal is close[t] / close[t-6 month-ends] - 1 on the back-adjusted series; only ratios are used. If fewer than 10 futures have a valid signal, hold nothing. Break ties deterministically, for example by ticker order. Gross exposure is exactly 2.0; make sure floating-point rounding does not push it above the limit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-momentum-commodity-bakshi-2017 --match yes` (or `--match no --note "..."`)

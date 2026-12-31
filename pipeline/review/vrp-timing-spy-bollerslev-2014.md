# Variance Risk Premium Timing of High-Yield Credit (`vrp-timing-spy-bollerslev-2014`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Stock Return Predictability and Variance Risk Premia: Statistical Inference and International Evidence (Tim Bollerslev, James Marrone, Lai Xu, Hao Zhou, 2014). https://doi.org/10.1017/s0022109014000453
- Found by: openalex (`doi:10.1017/s0022109014000453#variance-risk-premium-timing-of-credit`); text used: full text (https://www.federalreserve.gov/pubs/feds/2011/201152/201152pap.pdf), read in memory, references and proofs removed (6,971 characters)
- One of several strategies in this paper: Variance risk premium timing of credit: Apply the same monthly US variance risk premium signal, with four-month overlapping holding, to a duration-hedged credit spread: long HYG and short IEF when the premium is high, otherwise flat. ^VIX and ^GSPC are used as signals only.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no credit strategy or credit test, so this entry is only a transfer of its US variance risk premium signal and four-month horizon from stock indexes to credit, which the task permits. It needs only free daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, International Evidence, introduction)
- Rule 2: found in the paper (Section 3.1, Data and Summary Statistics); our own choice: 21-session window and log returns
- Rule 3: found in the paper (Section 2.1, Simulation Design); our own choice: division by 12 to express in monthly units
- Rule 4: found in the paper (Abstract of the working paper); our own choice: 24-month median threshold and binary signal
- Rule 5: found in the paper (Section 3.2, Country Specific Variance Risk Premia Regressions); our own choice: overlapping four-month holding with equal quarters
- Rule 6: our own choice: the whole rule: credit as the traded market, HYG and IEF proxies, 0.5 hedge ratio, long-or-flat sizing

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade a rate-hedged high-yield position (long HYG, short IEF). The paper has no credit strategy or credit test; it studies only equity index returns, and mentions credit-spread predictability only as other authors' work. Drop this entry as a paper strategy, or apply the signal to the S&P 500 equity index the paper tests. (the paper: "that the variance risk premium also helps predict credit spreads")

## Notes from extraction to coding
Take month-ends from the dates in the price history; the decision date is the latest one. For each of the four signals, compute the 24-value median over the window ending at that signal's month-end, so 27 month-end VRP values are needed (about 590 sessions). If fewer are available, return zero weights. Each month-end VRP needs 21 log returns, i.e. 22 closes of ^GSPC. Forward-fill a missing ^VIX close from the previous session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vrp-timing-spy-bollerslev-2014 --match yes` (or `--match no --note "..."`)

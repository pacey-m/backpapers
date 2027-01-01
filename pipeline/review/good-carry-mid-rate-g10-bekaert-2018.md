# G10 Dollar Carry (`good-carry-mid-rate-g10-bekaert-2018`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Good Carry, Bad Carry (Geert Bekaert, George Panayotov, 2020). https://doi.org/10.1017/s0022109019000887
- Found by: openalex (`doi:10.1017/s0022109019000887#g10-dollar-carry`); text used: full text (https://www.nber.org/system/files/working_papers/w25420/w25420.pdf), read in memory, references and proofs removed (5,900 characters)
- One of several strategies in this paper: G10 dollar carry: Each month, go long all nine non-dollar G10 currencies against the US dollar in equal weights if their average interest rate exceeds the US rate, and short all of them otherwise.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the dollar carry trade (all nine non-dollar G10 currencies bought or sold against the USD according to the sign of their average interest differential), forms it on G10 data and reports its returns. The rule needs only exchange rates and interest differentials, which the engine has.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0419, annual vol: None
- Where: Table 6, column DC, row 'avg. total ret.': 4.19% a year for the G-10 dollar carry trade, over the paper's 12/1984 to 6/2014 sample. No Sharpe ratio is given as a number for this trade.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 10 caption)
- Rule 2: found in the paper (Section I, Introduction)
- Rule 3: found in the paper (Section VI, opening paragraphs; Appendix OA-I footnote 2); our own choice: Holding nothing when the average is exactly zero.
- Rule 4: found in the paper (Section II, Data and carry trade design)

## Notes from extraction to coding
Compute each currency's foreign-minus-USD differential from the pair's rate difference: use it as is for XXX_USD pairs and flip its sign for USD_XXX pairs. The signal is the sign of the simple mean across currencies, not of a median or of each currency separately. If a differential is missing on a decision date, average over the available currencies and give each of them a weight of 1/N (edge case only). Take the position at the first month-end with data; no lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review good-carry-mid-rate-g10-bekaert-2018 --match yes` (or `--match no --note "..."`)

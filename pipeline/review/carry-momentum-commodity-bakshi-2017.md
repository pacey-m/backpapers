# Commodity Carry Long-Short (Five Most Backwardated vs Five Most Contangoed) (`carry-momentum-commodity-bakshi-2017`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Understanding the Sources of Risk Underlying the Cross Section of Commodity Returns (Gurdip Bakshi, Xiaohui Gao, Alberto G. P. Rossi, 2017). https://doi.org/10.1287/mnsc.2017.2840
- Found by: openalex (`doi:10.1287/mnsc.2017.2840`); text used: full text (https://conference.nber.org/conf_papers/f69874/f69874.pdf), read in memory, references and proofs removed (9,824 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a monthly long-short commodity carry portfolio (long the five most backwardated, short the five most contangoed), which daily futures roll yields can reproduce on 21 of its 29 commodities. The earlier entry's 12-month momentum and equal carry/momentum capital split are wrong: the paper's momentum uses six months, and carry and momentum are tested as separate factors.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.73, annual return: 0.1634, annual vol: 0.2226
- Where: Table 1, Panel A, column C5 (also Table Appendix-II, CARRY): annualised monthly excess returns, January 1970 to September 2011, 29 commodities, before costs; October 2013 working-paper version.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data description); our own choice: Restricted to the 21 of the 29 commodities that the engine has; eligibility requires a roll yield on the date.
- Rule 2: found in the paper (Appendix A); our own choice: Annualised roll yield of the engine's front and next contracts instead of the raw log price ratio.
- Rule 3: found in the paper (Appendix A, after equation (A2)); our own choice: Holding all backwardated markets when fewer than five qualify.
- Rule 4: found in the paper (Appendix A, after equation (A2)); our own choice: Shorting all contangoed markets when fewer than five qualify.
- Rule 5: found in the paper (Table 1 caption); our own choice: Treatment of legs with fewer than five names or none.
- Rule 6: found in the paper (Table 1 caption)

## Notes from extraction to coding
Roll yield: positive = backwardation. Exclude markets with a missing (NaN) roll yield; a roll yield of exactly zero belongs to neither side. Long = up to 5 largest strictly positive values, short = up to 5 most negative strictly negative values. Break ties by instrument order. Each leg's weights are +1/n_long and -1/n_short. Decide from the first month-end available; no price-history warm-up is needed beyond having a roll yield.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-momentum-commodity-bakshi-2017 --match yes` (or `--match no --note "..."`)

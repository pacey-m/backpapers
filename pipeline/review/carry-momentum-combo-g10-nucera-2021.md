# Currency Carry High-minus-Low Portfolio (G10) (`carry-momentum-combo-g10-nucera-2021`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Currency Risk Premia Redux (Federico Nucera, Lucio Sarno, Gabriele Zinna, 2024). https://doi.org/10.1093/rfs/hhad049
- Found by: openalex (`doi:10.1093/rfs/hhad049`); text used: full text (https://www.wu.ac.at/fileadmin/wu/d/ri/isk/VSFX_2022/Paper/Session_V_2a_Sarno_Currency_Risk_Premia_Redux_0629.pdf), read in memory, references and proofs removed (11,191 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and reports a monthly high-minus-low currency carry portfolio, its dominant and best-performing strategy, and the signal (the interest-rate gap to the US) can be computed from our currency data. We cover only the G10 part of the authors' 49-currency universe.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.86, annual return: 0.0726, annual vol: 0.0839
- Where: Internet Appendix Table A3, Carry panel, CS column (high-minus-low P5 minus P1), 49-currency universe, 11/1983-12/2017, monthly, before transaction costs (May 2022 working-paper version).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction (data description)); our own choice: Restriction to the nine non-dollar G10 currencies, forced by the data.
- Rule 2: found in the paper (Internet Appendix, Section II, item 1 (Carry)); our own choice: Using the interest-rate difference directly in place of the forward discount.
- Rule 3: found in the paper (Internet Appendix, Section II, item 1 (Carry)); our own choice: Two currencies per extreme portfolio, the tie-break and the handling of missing data.
- Rule 4: found in the paper (Section 3.2, Test Assets)
- Rule 5: found in the paper (Internet Appendix, Section II, item 1 (Carry))

## Notes from extraction to coding
No lookback is needed, so the first month-end with data can trade. Read the rate difference on the decision date and make sure it is expressed as foreign minus US: this assumes the engine gives base minus quote, so flip the sign for the USD_ pairs. Then turn the currency position into a pair weight (negate for USD_ pairs). Rank on the foreign-minus-US value, sorting by (value, currency code) so ties are deterministic. Each active weight is exactly plus or minus 0.5, so gross exposure is 2.0 and must not exceed the cap through rounding. If fewer than four currencies are available, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-momentum-combo-g10-nucera-2021 --match yes` (or `--match no --note "..."`)

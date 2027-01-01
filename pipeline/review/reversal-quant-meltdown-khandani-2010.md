# Daily Dollar-Neutral Contrarian Stock Portfolio (Quant Meltdown) (`reversal-quant-meltdown-khandani-2010`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: What happened to the quants in August 2007? Evidence from factors and transactions data (Amir E. Khandani, Andrew W. Lo, 2011). https://doi.org/10.1016/j.finmar.2010.07.005
- Found by: openalex (`doi:10.1016/j.finmar.2010.07.005`); text used: full text (https://www.nber.org/system/files/working_papers/w14465/w14465.pdf), read in memory, references and proofs removed (8,986 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's daily contrarian (liquidity-provision) strategy needs only daily stock closes, so it can be run on point-in-time S&P 500 members. The engine's one-day execution delay is a material compromise for a one-day reversal signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, caption of Figure 6); our own choice: S&P 500 instead of S&P 1500, with membership as of the decision date.
- Rule 2: found in the paper (Section 5.1, below equation (3))
- Rule 3: found in the paper (Section 5.1, description of equation (3))
- Rule 4: found in the paper (Section 5.1, equation (3))
- Rule 5: found in the paper (Section 5.1, footnote on equation (13))
- Rule 6: found in the paper (Section 5.1, below equation (3))

## Notes from extraction to coding
Use the last two rows of the price frame for the members passed on the decision date. Do not forward-fill: drop any stock with a missing close on either day. Return the full target weight set every session, with zero for any previously held name that is no longer eligible. After scaling, the sum of absolute weights is 2; guard against floating-point overshoot of the gross limit, for example by multiplying by 0.999999. If there is only one row of history or no eligible stock, return zero weights. The metadata supplied with the task lists 2010 (online date); 2011 is used here as the journal issue year.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review reversal-quant-meltdown-khandani-2010 --match yes` (or `--match no --note "..."`)

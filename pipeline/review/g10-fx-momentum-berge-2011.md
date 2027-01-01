# G10 Currency Momentum with Interest Differential (`g10-fx-momentum-berge-2011`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Currency Carry Trades (Travis J. Berge, Òscar Jordà, Alan M. Taylor, 2011). https://doi.org/10.1086/658309
- Found by: openalex (`doi:10.1086/658309#g10-currency-momentum`); text used: full text (https://doi.org/10.3386/w16491), read in memory, references and proofs removed (5,958 characters)
- One of several strategies in this paper: G10 currency momentum: At each month-end, go long each of the nine G10 pairs against the dollar whose price rose over the past month and short each that fell, in equal weights. This signal is based on our recollection of the paper's companion strategies, not on the supplied abstract.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its own momentum strategy: trade each of nine G10 currencies in the direction of a forecast excess return, made of a fitted share of last month's spot move plus the interest differential. It needs only exchange rates and interest rates, though the authors' long rolling estimate of the coefficient has to be replaced by their published one.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.51, annual return: 0.033, annual vol: None
- Where: Table 2, Momentum column: out-of-sample equally weighted portfolio of nine currencies, January 2004 to December 2008, with a rolling-window estimated coefficient.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, data description); our own choice: Euro used for Germany
- Rule 2: found in the paper (Section 2, equation (1))
- Rule 3: found in the paper (Section 2, strategy definitions; Table 1 momentum column); our own choice: Coefficient held fixed at the full-sample estimate; annual rate divided by 12
- Rule 4: found in the paper (Section 2, strategy definitions); our own choice: Flat when the forecast is zero or missing
- Rule 5: found in the paper (Section 5, portfolio construction); our own choice: Scaling of each position to 1/9 of NAV

## Notes from extraction to coding
Sign convention: both the log change and the rate differential must be in 'foreign currency versus USD' terms. For USD_XXX pairs, negate the pair's log change and use foreign minus US rate, which is the negative of a base-minus-quote differential; check the engine's convention. The target weight on a USD_XXX pair is then the negative of the desired foreign-currency position: long JPY means a negative weight on USD_JPY. The annual rate differential is assumed to be a decimal fraction; convert if the engine gives percent. The month-end price is the last available close in each calendar month. The first decision needs one prior month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-fx-momentum-berge-2011 --match yes` (or `--match no --note "..."`)

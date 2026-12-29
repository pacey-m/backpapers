# Cross-Market Futures Carry on 22 Markets (`futures-carry-elangovan-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Predictable but Not Tradeable: A Pre-Registered Test of Retail Trading Strategies on US Stocks, Futures and Options, 2016–2026 (Shanmugam Elangovan, 2026). https://doi.org/10.5281/zenodo.25451118
- Found by: openalex (`doi:10.5281/zenodo.25451118#futures-carry-across-22-markets`); text used: full text (https://zenodo.org/records/25451119/files/Predictable_but_Not_Tradeable.pdf), read in memory, references and proofs removed (948 characters)
- One of several strategies in this paper: Futures carry across 22 markets: Go long futures with high roll yield (backwardation) and short those with low roll yield across equity index, bond, energy, metal, agricultural and currency futures, rebalanced monthly. The paper tests carry on 22 futures markets without giving the detailed rule in its text.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests carry on 22 futures markets, and the engine supplies each future's roll yield. The text does not state the detailed rule (it is in a separate rules file), so the construction uses standard choices and confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, Tests without stored trades); our own choice: Which 22 markets and the use of the front contract
- Rule 2: our own choice: Monthly rebalancing at month-end
- Rule 3: our own choice: Roll yield as the carry measure, without smoothing
- Rule 4: our own choice: Single cross-sectional ranking, top third long and bottom third short
- Rule 5: our own choice: Equal notional weights, gross exposure 2, no scaling, filters or stops

## Notes from extraction to coding
Use the engine's annualised roll yield for each market on the decision date. Drop markets with a NaN roll yield or no current price before ranking. If n = floor(N/3) is 0, hold nothing. Break ties by ticker order so the result is deterministic. Make sure floating-point rounding does not push the sum of absolute weights above 2 (for example, multiply the weights by 0.999999).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-carry-elangovan-2026 --match yes` (or `--match no --note "..."`)

# Weekly Commodity Futures Basis Spread (`commodity-basis-chi-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: News Sentiment and Commodity Futures Investing (Yeguang Chi, Lina El-Jahel, Thanh Vu, 2026). https://doi.org/10.2139/ssrn.7827262
- Found by: ssrn (`doi:10.2139/ssrn.7827262#commodity-futures-basis-long-short-weekly`); text used: full text (https://openrepository.aut.ac.nz/server/api/core/bitstreams/90d2efd6-4b85-4c20-bdfe-4eca92cc321c/content), read in memory, references and proofs removed (4,526 characters)
- One of several strategies in this paper: Commodity futures basis long-short (weekly): Each week, sort commodity futures into quartiles on the basis between nearby contracts, go long the lowest-basis (most backwardated) quartile and short the highest, trade at the next Monday's close and hold for one week (Table 3). The paper gives no basis formula, so the standard first-versus-second-contract definition would be our choice.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Table 3 reports a weekly long-short portfolio sorted on commodity futures basis, which can be built on CME futures with the engine's roll yield. It is a term-structure (carry) signal, distinct from the skewness spread already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.532, annual return: 0.10387, annual vol: None
- Where: Table 3, Basis row, Q4-Q1 long-short after transaction costs (Sharpe 0.532, average annualised return 10.387%); before costs the figures are 0.568 and 11.084%. Sample 1998-2021, 24 commodity futures.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1); our own choice: Only 20 of the 24 markets are available.
- Rule 2: found in the paper (Section 3.1)
- Rule 3: found in the paper (Section 3.1); our own choice: The basis formula (front against next contract), its annualisation and the handling of missing values.
- Rule 4: found in the paper (Section 3.1); our own choice: Rounding of the quartile size and the minimum of 8 markets.
- Rule 5: found in the paper (Table 3 note); our own choice: Equal weights within each leg.
- Rule 6: found in the paper (Section 3.1)

## Notes from extraction to coding
Use the engine's roll yield for each market directly as the score (higher = long). Do not flip its sign again: positive roll yield is backwardation and goes long. Forward-fill the roll yield by at most 5 sessions up to the decision date. Also require a valid price on the decision date (or within the same 5 sessions). k = n // 4. Break ties deterministically by the order of the instrument list (stable sort). Return a full weight vector every week, with zeros for unselected markets. The first decision can be made on the first week in which data exists; no long warm-up is needed.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: forbidden_calls: line 71: attribute '.__getitem__' is not allowed (no dunder attributes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-basis-chi-2025 --match yes` (or `--match no --note "..."`)

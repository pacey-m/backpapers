# Six-Month Winner-Minus-Loser Stock Momentum (Moroccan Study, Tested on S&P 500) (`xsmom-lekhal-2020`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Does the Adaptive Market Hypothesis explain the evolution of emerging markets efficiency? Evidence from the Moroccan financial market (Mostafa Lekhal, Ahmed El Oubani, 2020). https://doi.org/10.1016/j.heliyon.2020.e04429
- Found by: openalex (`doi:10.1016/j.heliyon.2020.e04429`); text used: full text (https://pmc.ncbi.nlm.nih.gov/articles/PMC7371764/), read in memory, references and proofs removed (13,977 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's strategy is a 6-month/6-month cross-sectional winner-minus-loser momentum portfolio of individual stocks, which needs only closing prices. Casablanca stocks are not in our data, so the unchanged rule is tested on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1.3, Momentum profits test); our own choice: S&P 500 members in place of Casablanca stocks; eligibility requirement
- Rule 2: found in the paper (Figure 7 notes, Section 4.3)
- Rule 3: found in the paper (Section 3.1.3); our own choice: rounding of the quintile size
- Rule 4: found in the paper (Figure 7 notes, Section 4.3); our own choice: 100% of NAV per leg
- Rule 5: found in the paper (Section 3.1.3); our own choice: reset to equal weights within each cohort at every rebalance

## Notes from extraction to coding
Take month-end closes as the last available session of each calendar month up to the decision date; the decision date is the end of month t. For cohort k (k = 0..5), the formation return is M[-2-k] / M[-8-k] - 1, where M[-1] is the month-end close of month t. This needs 13 month-end closes. Require a non-missing close on the decision date and at both endpoints, so each leg is drawn only from currently tradable members. Do not forward-fill across long gaps. Break ties deterministically (stable sort after ordering by ticker). If fewer than six cohorts can be formed because history is short, return a flat portfolio. Stocks not selected get weight 0, including any previously held.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review xsmom-lekhal-2020 --match yes` (or `--match no --note "..."`)

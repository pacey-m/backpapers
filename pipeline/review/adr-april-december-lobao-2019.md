# April and December Effect in ADRs (`adr-april-december-lobao-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Seasonal anomalies in the market for American depository receipts (Júlio Lob�ão, 2019). https://doi.org/10.1108/jefas-09-2018-0088
- Found by: openalex (`doi:10.1108/jefas-09-2018-0088#adr-april-and-december-effect`); text used: full text (https://revistas.esan.edu.pe/index.php/jefas/article/download/72/55), read in memory, references and proofs removed (9,673 characters)
- One of several strategies in this paper: ADR April and December Effect: Hold the international-equity ETF proxies for the ADR indices (VEU, EFA, EEM) only during April and December, the months with higher daily returns in the paper, and stay in cash otherwise; monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper trades nothing, but it reports higher ADR-index returns in April and December as a finding, which can be traded with a calendar rule on a fund holding the same kind of stocks. This signal and holding period differ from the turn-of-month and pre-holiday entries.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and methodology, index description); our own choice: Using VEU as the stand-in and a 100% weight.
- Rule 2: found in the paper (Section 4.1, discussion of Table II); our own choice: Buying and selling at the month-boundary closes to capture April's daily returns.
- Rule 3: found in the paper (Section 4.1, discussion of Table II); our own choice: Buying and selling at the month-boundary closes to capture December's daily returns.
- Rule 4: our own choice: Holding cash and not shorting in the other ten months.
- Rule 5: our own choice: The whole order-timing procedure.

## Notes from extraction to coding
Compute n1 and n2 from date arithmetic only, never from future price rows. Skip weekends and NYSE holidays. The holidays that can matter at these month boundaries are Good Friday (from the Easter computus; for example 2018-03-30 and 2024-03-29), Thanksgiving (fourth Thursday of November), New Year's Day (Jan 1, or Jan 2 when Jan 1 is a Sunday; there is no closure on Dec 31 when Jan 1 is a Saturday) and Christmas (observed). One-off closures in the past did not change which month n2 fell in. On the first call, set the target implied by n2, even if that is in the middle of April or December. While invested, do not resend the weight every day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adr-april-december-lobao-2019 --match yes` (or `--match no --note "..."`)

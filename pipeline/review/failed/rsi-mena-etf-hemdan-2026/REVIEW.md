# Monthly RSI 30/70 Rule on MENA Equity Markets (`rsi-mena-etf-hemdan-2026`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: Testing Weak-Form Market Efficiency in MENA Equity Markets: Evidence from Traditional Econometrics and Machine Learning Approaches (Mostafa Mohamed Hemdan, 2026). https://doi.org/10.64190/abj.2026.82
- Found by: openalex (`doi:10.64190/abj.2026.82`); text used: full text (https://aradojournal.org/index.php/abj/article/download/82/151), read in memory, references and proofs removed (13,371 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The only trading rule the paper defines and reports returns for is a monthly 14-period RSI 30/70 rule on its MENA indices; the Random Forest is scored only on classification accuracy. The RSI rule can be computed in full from prices for the five markets with a usable US-listed country ETF (Saudi Arabia, Israel, Qatar, the UAE and Kuwait).

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, p. 177); our own choice: Equal 20% slices in one combined portfolio; the restriction to five markets with ETFs and the choice of those ETFs.
- Rule 2: found in the paper (Section 3.2.5, p. 179); our own choice: The seeding of Wilder's averages with the simple mean of the first 14 changes, and cash until an RSI exists.
- Rule 3: found in the paper (Section 3.2.5, p. 179)
- Rule 4: found in the paper (Section 3.2.5, p. 179); our own choice: Holding the position between signals and starting from cash.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Kuwait is dropped because its ETF starts in 2020, although the paper tests it and a US-listed fund (KWT) exists. A late start doesn't force exclusion. Add KWT as a fifth equal slice, held in cash until it has enough monthly history for the 14-period RSI, without delaying the other markets. (the paper: "the Kuwait Stock Exchange Index (KSEXBKM), the Qatar Market Index (QTRMRKT)")

## Notes from extraction to coding
Take month-end closes as the last available close of each calendar month up to and including the decision date, ignoring missing values before an ETF's listing. An ETF needs at least 15 month-end closes (14 changes) before it has an RSI; until then its slice stays in cash. If the average loss is 0, RSI = 100; if both averages are 0, treat RSI as 50. Comparisons are strict (< 30, > 70). The state is path dependent: on the first decision, replay the rule over all month-end RSI values in the price window, starting from cash. On later decisions, treat a slice as invested if it is currently held, so that an entry older than the price window is not lost. Keep the target weight at 0.20 for an invested slice.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-mena-etf-hemdan-2026 --match yes` (or `--match no --note "..."`)

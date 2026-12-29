# Singapore Turn-of-the-Month Timing (`tom-singapore-roup-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: The Turn of the Month Is at the End of the Month in Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and Decay, 2000–2026 (Abdul Roup, 2026). https://doi.org/10.5281/zenodo.24680410
- Found by: openalex (`doi:10.5281/zenodo.24680410#singapore-standard-turn-of-month-window`); text used: full text (https://zenodo.org/records/24680411/files/paper.pdf), read in memory, references and proofs removed (1,911 characters)
- One of several strategies in this paper: Singapore standard turn-of-month window: Hold the iShares MSCI Singapore ETF (EWS) from the last trading day of the month through the third trading day of the next month, cash otherwise. The paper found its strongest full-sample index-level TOM premium in Singapore. Uses daily rebalancing with a calendar-based entry and exit.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a Singapore timing rule in full (long the index only on the last trading day of the month and the first three of the next, cash otherwise), and it can be tested with daily closes of a Singapore ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.52, annual return: 0.0359, annual vol: 0.074
- Where: Table 4, Singapore row, window W(-1,+3), Straits Times Index, Jan 2000 to Nov 2026, gross of costs (CAGR, volatility, Sharpe). The paper's net Sharpe at 25 bps one-way cost is -0.30.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Strategy accounting, pp. 3-4)
- Rule 2: found in the paper (Section 2, Window definition, p. 3); our own choice: NYSE sessions are used as the trading days
- Rule 3: found in the paper (Section 7, limitation (6)); our own choice: the two-session lead in the decision date, which follows from the engine's next-close fills
- Rule 4: found in the paper (Section 2, Strategy accounting, p. 4)

## Notes from extraction to coding
Finding the session two after d needs the future NYSE calendar, which must not come from the price data. Build it by rule with pandas: weekdays minus New Year's Day, Martin Luther King Jr. Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with NYSE weekend-observance rules (a New Year's Day that falls on Saturday is not observed on the preceding Friday). One-off closures (2018-12-05, 2025-01-09) may be hard-coded. Then take the second session after d and test whether it is the last session of its month or among the first three sessions of its month. Return the target weight on every decision date (1.0 or 0.0). Check: a decision on the third-to-last session gives 1.0, and a decision on the second session of a month gives 0.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tom-singapore-roup-2026 --match yes` (or `--match no --note "..."`)

# Turn of the Month Held Only in Market Uptrends (`tom-uptrend-mthembu-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Six Remixed Anomalies, One Frozen Test: Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the Month Does Not (Sihlangu Mthembu, 2026). https://doi.org/10.5281/zenodo.24629009
- Found by: openalex (`doi:10.5281/zenodo.24629009#turn-of-the-month-in-uptrends`); text used: full text (https://zenodo.org/records/24629010/files/Mthembu-2026-Six-Remixed-Anomalies.pdf), read in memory, references and proofs removed (2,882 characters)
- One of several strategies in this paper: Turn of the month in uptrends: Hold SPY only over the turn-of-the-month window (last trading day of the month through the first few trading days of the next) and only when the market is in an uptrend, for example SPY above its 10-month moving average; hold cash otherwise. This was the paper's finalist, and it failed in the holdout. Daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its finalist, a turn-of-the-month rule filtered by a 200-day average, with a chosen variant (k=1, j=3), and it needs only daily closes of a broad US market proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.22, annual return: 0.03, annual vol: None
- Where: Section 3.2 and Table 2: turn of month + trend, chosen variant (k=1, j=3, trend filter), holdout 2000-2026 on the Fama-French market, net of 0.05% one-way costs, Sharpe in excess of cash.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.2, Turn of the month); our own choice: SPY as the market proxy; 100% weight
- Rule 2: found in the paper (Table 5, chosen variant); our own choice: Counting of the window as last session plus first three sessions
- Rule 3: found in the paper (Section 2.2, Turn of the month); our own choice: Simple average of daily closes, checked on every decision date in the window
- Rule 4: found in the paper (Section 2.1, Pre-registration); our own choice: Mapping of the window onto decision dates
- Rule 5: found in the paper (Section 2.2, Turn of the month); our own choice: Cash earns nothing instead of the T-bill rate

## Notes from extraction to coding
Return an explicit weight (1.0 or 0.0) on every date, not 'no change'.

First session of a month: the previous date in the price index is in a different month.

Third-to-last, second-to-last and last session: count the scheduled NYSE sessions after the decision date within the same calendar month, and require 2 or fewer. Do not use future rows of data.

Build the holiday set in code for any year:
- New Year's Day: a Sunday holiday moves to Monday; a Saturday holiday is not observed on the preceding Friday.
- MLK Day, Presidents' Day, Good Friday (from the Easter computation), Memorial Day.
- Juneteenth from 2022.
- Independence Day and Christmas: Saturday moves to Friday, Sunday to Monday.
- Labor Day and Thanksgiving.

If fewer than 200 closes are available, hold 0.

The one-session execution delay already matches the paper's convention (the trade at close t uses data to t-1), so add no extra lag.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tom-uptrend-mthembu-2026 --match yes` (or `--match no --note "..."`)

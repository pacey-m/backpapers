# Parabolic-Spike Gain Trim with Staged Drawdown Re-entry (Taiwan Equities) (`parabolic-trim-dd-rebuy-qqq-chen-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Decoupling Take-Profit, Reset Rules, and Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging (Cheng-An Chen, 2026). https://doi.org/10.5281/zenodo.25409579
- Found by: openalex (`doi:10.5281/zenodo.25409579`); text used: full text (https://zenodo.org/records/25409580/files/Decoupling%20Take-Profit,%20Reset%20Rules,%20and%20Reinvestment%20Anchors%20in%20Long-Horizon%20ETF%20Dollar-Cost%20Averaging.pdf), read in memory, references and proofs removed (1,469 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's recommended overlay (rare gain trimming above the 20-day average, then staged re-buying on drawdowns) needs only daily closes and can be tested on a US-listed Taiwan equity ETF. Monthly contributions and the long-run cost basis have to be approximated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.539, annual return: None, annual vol: None
- Where: Table 5 (Study 2B), row 'Classic (-15/-25/-35)' with the peak_dd anchor: 0050.TW, 2007-2026, time-weighted returns, risk-free rate 1.5%. The table's XIRR of 16.51% is money-weighted, so it is not given as an annual return.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.4); our own choice: Use of EWT in place of 0050.TW.
- Rule 2: found in the paper (Section 3.2); our own choice: Daily replay, cost basis limited to the supplied history, and no contributions added to holdings.
- Rule 3: found in the paper (Section 3.3, Study 1)
- Rule 4: found in the paper (Section 3.3, Study 2); our own choice: Acting only on the highest tier reached and locking the lower ones.
- Rule 5: found in the paper (Section 3.3, Study 2); our own choice: A tier is used only if something was sold; the sell cost is left out of the cap formula.
- Rule 6: found in the paper (Section 3.3, Study 2)
- Rule 7: found in the paper (Section 3.3, Study 2); our own choice: Separate counters for sales and re-purchases.
- Rule 8: found in the paper (Table 5 note, p. 7); our own choice: Only the deepest tier applies, tiers may repeat, and no re-purchase on a sale day.
- Rule 9: our own choice: Translating the replayed account into a daily target weight.

## Notes from extraction to coding
Keep the function stateless: replay from scratch on every call using only the supplied closes. Drop missing values first. With n closes (indices 0..n-1), replay indices 252..n-1; if n <= 252, return weight 1.0. A monthly purchase date is the first session of each calendar month with day >= 15; if a month has none, buy on the first session of the next month and still count that next month's own purchase. If no purchase has happened yet, G = 0. Order within a replayed day: (1) E *= P[u]/P[u-1]; (2) compute Bias and DD; (3) unlock the tiers if Bias <= 0 or DD <= -0.08; (4) sale, if the sell cooldown has passed (u - last_sale >= 21); (5) otherwise re-purchase, if u - last_buy >= 21. A sale moves S from E to C with no cost deducted, since the engine charges costs. Return E/(E+C) for EWT.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review parabolic-trim-dd-rebuy-qqq-chen-2026 --match yes` (or `--match no --note "..."`)

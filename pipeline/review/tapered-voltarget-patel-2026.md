# Volatility Targeting with a Tapered Return Window (`tapered-voltarget-patel-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: When a shock leaves the window: Trading less at the same signal age (Zeel Patel, 2026). https://doi.org/10.5281/zenodo.25791664
- Found by: openalex (`doi:10.5281/zenodo.25791664`); text used: full text (https://zenodo.org/records/25791665/files/When%20a%20shock%20leaves%20the%20window.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only daily equity and bill returns, and the paper gives the filter weights and the sizing formula exactly, so it can be built with a US equity ETF and a T-bill ETF. It is a long-only volatility target, so its returns will largely follow the stock market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.6, annual return: 0.0851, annual vol: 0.1029
- Where: Page 4, US results table, 'Taper' row: 10% volatility target, 1991 to October 2026, after 5 bp trading fees. Return is annualised compound total return; Sharpe and risk use returns in excess of the bill rate.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Page 2, Filter design, first paragraph); our own choice: VTI and BIL as proxies for the market and the risk-free rate
- Rule 2: found in the paper (Page 2, Certificate paragraph)
- Rule 3: found in the paper (Page 2, first paragraph)
- Rule 4: found in the paper (Page 2, From a signal to a trade); our own choice: BIL as the bill holding
- Rule 5: found in the paper (Page 2, From a signal to a trade)

## Notes from extraction to coding
Precompute d(k) for k = 1..40 and w(i) = sum of d(k) for k > i, i = 0..26. As a check, sum(w) = 1, sum(i*w(i)) = 10 and w(0) is about 0.048583. Order x so that i = 0 is the return ending on the decision date. This needs 28 closes of both VTI and BIL; if fewer are available or any are missing, return no position. Return weights for both tickers on every session, with VTI = e and BIL = 1 - e.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tapered-voltarget-patel-2026 --match yes` (or `--match no --note "..."`)

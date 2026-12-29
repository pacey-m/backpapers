# Variance-Managed Long-Only Top-20 Momentum (`vm-longonly-mom-top20-shah-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: A Simulation Gate Fails for Variance-Managed Long-Only Momentum on NSE Data (Mann Shah, 2026). https://doi.org/10.5281/zenodo.25047508
- Found by: openalex (`doi:10.5281/zenodo.25047508`); text used: full text (https://zenodo.org/records/25047509/files/variance_managed_momentum_gate_paper.pdf), read in memory, references and proofs removed (1,830 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule (12-1 momentum, top 20 stocks, inverse-volatility exposure with a floor, cap and no-trade band) needs only daily prices. Indian NSE stocks are not in our data, so it is tested on point-in-time S&P 500 members as a proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.84, annual return: 0.215, annual vol: 0.282
- Where: Table 2 and Section 5: managed book, lane C (2011-01 to 2021-12), exploratory run on Indian NSE stocks, net of costs and before tax. The annual return is the CAGR. The unmanaged book also had a Sharpe ratio of 0.84.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Rule); our own choice: Execution at the next close instead of the paper's next open
- Rule 2: found in the paper (Section 1, Rule); our own choice: 252-session window; S&P 500 universe instead of the traded-value screen and price cap
- Rule 3: found in the paper (Section 1, Rule); our own choice: Month-end measurement of the 12-1 return
- Rule 4: found in the paper (Section 1, Rule (costs); Table 2 gives 5.96 sales a month); our own choice: Trading only entries and exits (inferred from the sales count), entrant sizing and equal weights at first formation
- Rule 5: found in the paper (Section 1, Rule); our own choice: Gross-of-cost reconstruction, execution lag and the 252-day annualisation
- Rule 6: found in the paper (Section 5, exploratory run); our own choice: Applying the Indian value to US stocks
- Rule 7: found in the paper (Section 1, Rule)
- Rule 8: found in the paper (Section 1, Rule); our own choice: Starting exposure of 1
- Rule 9: found in the paper (Abstract); our own choice: Proportional scaling of holdings when exposure changes; no resizing otherwise

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules reset all 20 holdings to equal weight every month-end, which would trim retained winners and give roughly twice the paper's sales. The paper reports about six sales a month, consistent with trading only entries and exits. Retained names should drift, with resizing on exposure changes. (the paper: "about 1% a year at five sales a month")

## Notes from extraction to coding
Month-ends are the last session of each calendar month in the price index. For each historical month-end k, select the top 20 using only data up to k, with the same eligibility rules. A stock with a missing momentum endpoint is not eligible. Compute daily returns without forward-filling across long gaps. If a held stock has no return on a day, treat it as 0 in the rebuilt book.

Live holdings: retained names must be returned at their current drifted weights as of the decision close, so that they are not traded. Use the current position weights the engine provides. If it does not provide them, derive the drift from each position's entry information and the price window. Do not reset retained names to 1/20. If the list and the held exposure are both unchanged, return 'no change'.

Entrant weight = (sum of current weights of the stocks being sold) / (number of entrants). If nothing is held yet, use e / 20 each. If the held exposure changes, first apply the exits and entrants, then multiply all weights so that they sum to the new e. Gross weight must never exceed 1.

To get the held exposure, replay month-ends in order from the earliest one in the window that has 126 book returns behind it, starting at e = 1. At each, compute target = clip(0.268 / sigma_hat, 0.25, 1), and set e = target if abs(target - e) >= 0.20 - 1e-12 or (target >= 1 and e < 1). The exposure 'changes' on the current date only if this last step changes e.

If fewer than 126 book returns exist at the current date, use e = 1. If fewer than 20 stocks are eligible, hold those available, each new one at no more than e / 20. The function receives only the columns of the current day's members, so historical selections are made among them.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vm-longonly-mom-top20-shah-2026 --match yes` (or `--match no --note "..."`)

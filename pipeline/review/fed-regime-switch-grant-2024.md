# Fed Policy Regime Switch Between Stocks and Treasuries (`fed-regime-switch-grant-2024`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Presidential Elections and Asset Returns: An Update and Extension for Active Investors (James L. Grant, Emery A. Trahan, 2024). https://doi.org/10.3905/jwm.2024.1.248
- Found by: openalex (`doi:10.3905/jwm.2024.1.248#monetary-policy-regime-stock-bond-switch`); text used: abstract only (no open full text)
- One of several strategies in this paper: Monetary policy regime stock-bond switch: At each month-end, use the 6-month change in the 13-week T-bill yield (^IRX, signal only) as a proxy for Federal Reserve policy: hold SPY when the yield has fallen (expansive) and IEF otherwise (restrictive). Rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract links monetary policy conditions to stock, bond and T-bill returns, and a T-bill yield proxy for policy direction gives a testable monthly stock-bond switch. Its signal is interest-rate direction, so it is distinct from a rule based on elections or political control.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end ^IRX values from the daily series: forward-fill, then take the value on the last session of each month up to the decision date. Compare the last value with the one six positions earlier (7 month-end points are needed). ^IRX can be near zero or slightly negative (for example in 2020), so use differences only. Return weights for SPY and IEF that sum to 1, with ^IRX at 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fed-regime-switch-grant-2024 --match yes` (or `--match no --note "..."`)

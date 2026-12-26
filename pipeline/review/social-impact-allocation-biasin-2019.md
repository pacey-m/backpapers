# Mean-Variance Timing of Social Impact Stocks Against Government Bonds (`social-impact-allocation-biasin-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Macro Asset Allocation with Social Impact Investments (Massimo Biasin, Roy Cerqueti, Emanuela Giacomini, Nicoletta Marinelli, Anna Grazia Quaranta, Luca Riccetti, 2019). https://doi.org/10.3390/su11113140
- Found by: openalex (`doi:10.3390/su11113140`); text used: open-access PDF (https://www.mdpi.com/2071-1050/11/11/3140/pdf?version=1559630032), read in memory, references and proofs removed (8,535 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main result is a monthly mean-variance allocation between a social impact stock index and government bonds, which needs only daily prices. The hand-built 50-stock index cannot be rebuilt without survivorship and selection problems, but a sector-matched ETF basket is a testable, if loose, proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 4, panel b gives 0.2801 for the mean-variance SIFSI + bond portfolio with risk aversion 5. It appears to be a non-annualised ratio on monthly (22-day) returns, so no annualised Sharpe ratio is recorded.

## Notes from extraction to coding
Compute returns on dates where all six ETFs have prices (drop rows with missing values before taking the last 600 returns). The GARCH recursion is h[t+1] = omega + a*e[t]^2 + b*h[t], with h[0] = v; h1 is the value after the last residual. The log-likelihood is -0.5*sum(log h + e^2/h). On ties keep the first grid point (a ascending, then b ascending). Use an integer grid to avoid floating-point drift. If the denominator of wE is not positive or any input is not finite, hold nothing. Gross exposure equals 2 exactly at the limits, so guard against rounding pushing it above 2, for example by multiplying the weights by 0.9999.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review social-impact-allocation-biasin-2019 --match yes` (or `--match no --note "..."`)

# Daily Inverse-Variance Weighting Across Five Asset Sleeves (`ewma-invvar-sleeves-ramanathan-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: From Descriptive Atlas to Tradeable Signal: An Out-of-Sample Test of the Multi-Asset Conditional Exceedance Framework as a Portfolio Tilt Strategy (Arun Ramanathan, 2026). https://doi.org/10.5281/zenodo.20807268
- Found by: openalex (`doi:10.5281/zenodo.20807268`); text used: full text (https://zenodo.org/records/20815386/files/CPE_Portfolio_Tilt_OOS_2025_final.pdf), read in memory, references and proofs removed (1,500 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a daily five-sleeve EWMA inverse-variance portfolio (Section 6) that daily prices can reproduce with only two instrument stand-ins and a later execution. Its main conditional exceedance tilt depends on a screen that cannot be rebuilt closely, so it is listed as a separate entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.649, annual return: 0.0282, annual vol: 0.0447
- Where: Table 5, Section 6.1, row (b): dynamic EWMA inverse-variance weights without tilt, calendar year 2025 only (250 trading days; the return is the year's total return), before transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.4); our own choice: GLD in place of GC=F and GBTC in place of BTC-USD
- Rule 2: found in the paper (Section 6.1); our own choice: Simple rather than logarithmic returns
- Rule 3: found in the paper (Section 6.1); our own choice: Starting value of the recursion
- Rule 4: found in the paper (Section 6.1)
- Rule 5: found in the paper (Section 6, introduction)
- Rule 6: found in the paper (Section 2.4)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules tilt whenever both funds exceed their thresholds, without testing the SPY relationship. The paper keeps a configuration only if training CPE ≥0.80 and lift ≥1.50 (also n≥100). Each year, test SPY's 63-session forward exceedance on prior data (reported lift implies the 70th percentile); otherwise stay neutral. List any relaxed n floor. (the paper: "A configuration survives only if CPE ≥ 0.80, lift ≥ 1.50")
- The three-episode floor and hit-rate gate are dropped, so the rules tilt in years where the paper's walk-forward had this channel inactive. Apply both to prior-year firings: new episode after gaps over 189 sessions; outcome measured from each episode's last firing; require at least 3 episodes and hit rate above 50%, otherwise neutral. (the paper: "Apply a hard floor of three independent episodes: below that floor, conviction is zero")

## Notes from extraction to coding
Stateless. Take simple daily returns of the five funds over all history up to the decision date and drop the first empty row. (returns**2).ewm(alpha=0.06, adjust=False).mean() gives exactly the stated recursion; use its last row. Then w = 1/var; w /= w.sum(); w = w.clip(0, 0.5); w /= w.sum(). Do not demean the returns, do not iterate the clipping, and add no tilt, volatility target or other filter. If a fund has no valid return or a zero variance (not expected after 2015), return no change. A large UUP weight, often above half, is expected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ewma-invvar-sleeves-ramanathan-2026 --match yes` (or `--match no --note "..."`)

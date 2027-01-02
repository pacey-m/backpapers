# Credit-Surge Signal for Sector ETFs and Investment-Grade Bonds (`credit-surge-sectors-ramanathan-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: From Descriptive Atlas to Tradeable Signal: An Out-of-Sample Test of the Multi-Asset Conditional Exceedance Framework as a Portfolio Tilt Strategy (Arun Ramanathan, 2026). https://doi.org/10.5281/zenodo.20807268
- Found by: openalex (`doi:10.5281/zenodo.20807268#credit-surge-signal-for-sector-etfs`); text used: full text (https://zenodo.org/records/20815386/files/CPE_Portfolio_Tilt_OOS_2025_final.pdf), read in memory, references and proofs removed (1,500 characters)
- One of several strategies in this paper: Credit-surge signal for sector ETFs: Jointly high 5-session returns of the high-yield bond ETFs JNK and HYG are used as a bullish signal for XLY, XLI, XLP and LQD, each position held to its forecast horizon; daily (Sections 16.2 and 19.4).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper trades a computable signal (jointly high 5-session returns of JNK and HYG, bullish for XLY, XLI, XLP and LQD, held to a horizon) and it differs from the main entry in signal and instruments. It does not report the threshold or horizon of these signals, so ours is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 16.2)
- Rule 2: found in the paper (Section 16.4)
- Rule 3: found in the paper (Section 20.1); our own choice: 95th percentile threshold; history starting in 2015
- Rule 4: found in the paper (Section 2.3)
- Rule 5: found in the paper (Section 7.3); our own choice: 63-session holding horizon
- Rule 6: found in the paper (Section 8.1); our own choice: equal split across the four ETFs; using the shared pool instead of neutral-weight tilts

## Notes from extraction to coding
Compute everything statelessly from the price history passed in. For every session s, take the thresholds for the calendar year of s from returns dated no later than the last session of the previous year (count non-NaN values and require at least 500 for each ETF). Set surge[s] = r5_JNK[s] > thr_JNK and r5_HYG[s] > thr_HYG (strictly greater), and False where no threshold exists. Set new[s] = surge[s] and not surge[s-1]. The position is on if new[-63:] has any True. Use np.quantile with default linear interpolation. Return 0.25 in each of XLY, XLI, XLP, LQD when on, all zeros when off, and always 0 for JNK and HYG. With data from 2015, the first possible signals fall in 2018, so the book starts in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review credit-surge-sectors-ramanathan-2026 --match yes` (or `--match no --note "..."`)

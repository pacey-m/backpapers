# Path-Efficiency Long-Short Cross-Asset Trend (`spe-longshort-lee-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Two Frequencies of Institutional Friction: Path-Efficient Cross-Asset Momentum and Month-End Rebalancing Flows (Juhan Lee, 2026). https://doi.org/10.5281/zenodo.25828536
- Found by: openalex (`doi:10.5281/zenodo.25828536#signed-path-efficiency-long-short-trend-spe-ls`); text used: full text (https://zenodo.org/records/25828537/files/quantpedia_2027_paper.pdf), read in memory, references and proofs removed (3,636 characters)
- One of several strategies in this paper: Signed Path Efficiency long-short trend (SPE-LS): Monthly, on SPY, QQQ, IWM, EFA, EEM, VNQ, TLT, IEF, TIP, LQD, GLD and DBC: weights proportional to tanh(SPE/0.10) divided by 60-day volatility, with SPE averaged over 63, 126 and 252 days, scaled to 10% ex-ante volatility using a shrunk 60-day covariance matrix, gross exposure at most 1.8.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the long-short Signed Path Efficiency portfolio in closed form and reports its results, and all 12 ETFs and a T-bill yield are available. It differs from the library's long-only top-five entry because it is a signed, volatility-targeted portfolio across all assets with no month-end rebalancing trade.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.66, annual return: 0.0857, annual vol: 0.1107
- Where: Table 2, Panel B, row Pillar1_SPE_LS (Vol-Tgt): full sample 2007-2026, net of 5 bps one-way costs and 30 bps/yr borrow; annual return is CAGR. The same row gives Sharpe 0.80 for 2007-2016 and 0.51 for 2017-2026.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Pillar 1); our own choice: Execution at the next session's close is the engine's convention.
- Rule 2: found in the paper (Section 3.1, item 3); our own choice: ^IRX replaces DTB3; forward-filling missing values.
- Rule 3: found in the paper (Section 2.1, Equations (1)-(2)); our own choice: Staying flat until 252 excess returns exist.
- Rule 4: found in the paper (Section 4.1); our own choice: Sample standard deviation.
- Rule 5: found in the paper (Section 4.1, Long-Short Absolute-Return Variant (SPE-LS))
- Rule 6: found in the paper (Section 4.1, Long-Short Absolute-Return Variant (SPE-LS)); our own choice: Covariance from raw rather than excess returns.
- Rule 7: found in the paper (Section 3.2, item 2)

## Notes from extraction to coding
SPE: if the sum of absolute excess returns is zero, set SPE to 0. Compute rf on the full date index as irx.ffill().shift(2).clip(lower=0) / 25200, then subtract it from each ETF's pct_change. Use np.cov (ddof=1) on the last 60 return rows. If w' Sigma w is zero or not finite, return all-zero weights. The order is: vol-target scaling first, then the 1.8 gross cap. ^IRX must get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review spe-longshort-lee-2026 --match yes` (or `--match no --note "..."`)

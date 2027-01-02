# Volatility-Spike Equity Tilt on VIX Futures ETFs (`vix-etf-spike-equity-tilt-ramanathan-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: From Descriptive Atlas to Tradeable Signal: An Out-of-Sample Test of the Multi-Asset Conditional Exceedance Framework as a Portfolio Tilt Strategy (Arun Ramanathan, 2026). https://doi.org/10.5281/zenodo.20807268
- Found by: openalex (`doi:10.5281/zenodo.20807268#volatility-spike-conditional-exceedance-equity-tilt`); text used: full text (https://zenodo.org/records/20815386/files/CPE_Portfolio_Tilt_OOS_2025_final.pdf), read in memory, references and proofs removed (1,500 characters)
- One of several strategies in this paper: Volatility-spike conditional exceedance equity tilt: Five-sleeve book at fixed neutral weights (SPY, gold, TLT, bitcoin, UUP) that overweights SPY for 63 sessions after VIXM and VIXY both first exceed their training-period 95th percentiles of 126-session returns; checked daily (Sections 7 and 14-16).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests this tilt, but its own gates (at least 100 conditioning days and three separate episodes in prior data) need more history than is available from 2015. The tilt could not be active before 2024 at the earliest, so the signal cannot be tested over a long enough period.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.224, annual return: 0.1877, annual vol: 0.1515
- Where: Table 13 and Section 16.1: CPE five-sleeve hold-to-horizon with corrected neutral weights, calendar 2025 only, screen frozen at the end of 2024, zero transaction costs and zero risk-free rate.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules tilt in every year with a threshold. The paper re-derives annually (Section 20.1) and trades a configuration only if prior data give CPE ≥0.80, lift ≥1.5, n≥100, ≥3 episodes (gaps >1.5×126 sessions) and episode hit rate above 50%. Apply these gates at each year-end; otherwise no tilt. (the paper: "Apply a hard floor of three independent episodes: below")

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-etf-spike-equity-tilt-ramanathan-2026 --match yes` (or `--match no --note "..."`)

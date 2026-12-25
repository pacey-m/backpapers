# Volume-Confirmed Golden-Ratio Swing Overlay on Bitcoin and Ether (Hourly) (`vgre-crypto-hourly-swing-chan-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Volume-Weighted Golden Ratio Estimator (vGRE) for Drawdown and Tail-Risk Control in Wealth Management Portfolios (Lanz CWJ Chan, Wing‐Keung Wong, 2026). https://doi.org/10.47654/ijwm-v2y2026p1-23
- Found by: openalex (`doi:10.47654/ijwm-v2y2026p1-23#vgre-overlay-on-crypto`); text used: abstract only (no open full text)
- One of several strategies in this paper: vGRE overlay on crypto: The same volume-confirmed golden-ratio swing rule (long or cash) applied to BTC-USD and ETH-USD in equal halves, using 60-minute Coinbase bars with decisions every hour around the clock.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The golden-ratio swing rule with volume confirmation can be built from hourly Coinbase bars for BTC and ETH. It trades a different asset class around the clock, so it is distinct from the main index entry; only the abstract is available, so the exact rule is our assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 60-minute bars and 24 decision times: "01:00" to "23:00" plus "close". At each decision use only bars that have completed by then; the history must span at least 90 bars (about 4 days), so load previous days. If an hourly bar is missing, count the available bars rather than clock hours. Read each coin's state from the current position (weight above 0 means long). If a coin has no new bar at a decision time, keep its state. When one coin changes state, the other is reset to 0.5 or 0 according to its own state. The genetic optimisation is deliberately left out, so do not fit any parameters.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vgre-crypto-hourly-swing-chan-2026 --match yes` (or `--match no --note "..."`)

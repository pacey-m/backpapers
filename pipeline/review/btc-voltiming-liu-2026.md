# Bitcoin Volatility Timing with a Realised-Variance Forecast (`btc-voltiming-liu-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: The gap between BITVX and DVOL: Evidence from Bitcoin ETF options (Zhangxin Frank Liu, 2026). https://doi.org/10.1016/j.frl.2026.111253
- Found by: openalex (`doi:10.1016/j.frl.2026.111253`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract evaluates a volatility-timing Bitcoin investor and finds that adding BITVX improves neither forecasts nor utility, so the timing rule can be tested with a realised-variance forecast from daily BTC-USD prices. The implied-volatility indices are not available and are left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The calendar is crypto, with every day a session, and 'W' is the last session of the week. Compute log returns from the price window and drop NaNs. Predictors at s need 30 returns ending at s. The regression's last usable s is t-30. Use numpy.linalg.lstsq. Targets overlap, which is fine for point forecasts. If fewer than 30 returns are available, return weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-voltiming-liu-2026 --match yes` (or `--match no --note "..."`)

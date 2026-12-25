# Nasdaq Noise-Area Intraday Momentum (`noise-area-intraday-momentum-taylorcasamayor-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do Popular Day-Trading Strategies Work (Taylor-Casamayor, 2026). https://doi.org/10.5281/zenodo.25508780
- Found by: openalex (`doi:10.5281/zenodo.25508780`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says the only strategy to survive was an intraday momentum rule that follows unusually large moves away from the day's open, scaled by typical moves. That is the noise-area breakout, which can be tested with 1-minute QQQ data standing in for Nasdaq futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only; the paper reports roughly $15 per trade on a micro contract, with no Sharpe ratio.

## Notes from extraction to coding
Compute sigma_t per time-of-day using the previous 14 completed sessions (exclude today). On days with fewer than 14 prior sessions, stay flat. Flatten at close-1. Weights are +1, 0 or -1 of NAV.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review noise-area-intraday-momentum-taylorcasamayor-2026 --match yes` (or `--match no --note "..."`)

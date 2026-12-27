# Favourite-Buying Momentum in 15-Minute Bitcoin Event Contracts (`binary-momentum-agi-2026`)

- Outcome: **not_replicable** on 2026-12-27 (AI-generated, unverified)
- Paper: Calibration, Quadratic Fee Drag, and Pessimistic Fill Bounds on Short-Dated Binary Event Contracts: Empirical Evidence from Kalshi and Polymarket (Precious Agi, 2026). https://doi.org/10.5281/zenodo.25629057
- Found by: openalex (`doi:10.5281/zenodo.25629057`); text used: open-access PDF (https://zenodo.org/records/25629058/files/Agiphi_Research_WP01_2026.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The only trading rule is a retired momentum rule that buys the favoured side of 15-minute Kalshi Bitcoin binary contracts. Its signal and payoff depend on the contracts' own quotes, spreads and settlements, which the engine does not have, and a spot-Bitcoin substitute would be a different strategy of our own invention.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review binary-momentum-agi-2026 --match yes` (or `--match no --note "..."`)

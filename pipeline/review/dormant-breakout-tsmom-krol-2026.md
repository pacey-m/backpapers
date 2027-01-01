# Rejection from a Price-Void Edge (Ten Cryptocurrencies) (`dormant-breakout-tsmom-krol-2026`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Steretic Logic as a Risk Filter for Trend-Following Trading Systems: Gains over Classical Rules and Limits of the Theory (Oleksandr Krol, 2026). https://doi.org/10.5281/zenodo.24969583
- Found by: openalex (`doi:10.5281/zenodo.24969583#rejection-from-a-price-void-edge-ten-coins`); text used: full text (https://zenodo.org/records/24969584/files/sl_markets.pdf), read in memory, references and proofs removed (1,648 characters)
- One of several strategies in this paper: Rejection from a price-void edge (ten coins): A void is the gap left by an explosive candle (range at least 1.5 times ATR14, body at least 60% of range). When price returns to it, trade the rejection from its edge, on 4-hour or daily bars of ten cryptocurrencies.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a void-edge rejection trade (variant D) but only names it in one line. It does not state the entry, stop, target, time limit or which edge and direction are traded, so the author's rule cannot be copied.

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
      `python -m pipeline review dormant-breakout-tsmom-krol-2026 --match yes` (or `--match no --note "..."`)

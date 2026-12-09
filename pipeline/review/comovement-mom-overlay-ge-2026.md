# Volatility-Scaled Momentum with a Style Co-Movement Overlay (`comovement-mom-overlay-ge-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Co-Movement and Momentum Crashes: Three Pre-Registered Discovery-Confirmation Tests across 24 Equity Markets (Zongyuan GE, 2026). https://doi.org/10.2139/ssrn.7739258
- Found by: ssrn (`doi:10.2139/ssrn.7739258`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The abstract describes a testable overlay: cut a volatility-scaled momentum portfolio when co-movement among size and book-to-market portfolios is high. Both parts can be built from S&P 500 member prices and style ETF prices. Only the abstract is available, so every detail below is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decile size: n = max(1, floor(N/10)) stocks per leg, where N is the number of eligible stocks. Break ties in ranking by ticker for determinism. For the 126-session volatility, use daily simple returns of the selected stocks. Fill missing returns with 0 (for example for recently added members) and compute the weighted sum with the fixed raw weights. If the volatility is zero or NaN, use a volatility scale of 1. Month-end dates for the past 12 co-movement measures are the last session of each prior calendar month inside the price window. If fewer than 6 past measures are available, set z = 0 (overlay factor 1). On the first decisions, if fewer than 252 sessions of stock history are available, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review comovement-mom-overlay-ge-2026 --match yes` (or `--match no --note "..."`)

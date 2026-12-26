# Macro-Analogue Timing on Cross-Asset Futures (`macro-analogue-futures-sajadi-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Online Portfolio Selection Using Macroeconomic Pattern Matching (Seyed Mehrzad Asaad Sajadi, Sasan Barak, Ali Fereydooni, 2026). https://doi.org/10.1016/j.jedc.2026.105480
- Found by: openalex (`doi:10.1016/j.jedc.2026.105480#macro-analogue-timing-on-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Macro-analogue timing on futures: Monthly, match today's 21-session macro state (built from rate, oil, gold and currency futures returns) to the 50 most similar past sessions, then go long or short each of a cross-asset set of futures (ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, 6E=F, 6J=F) according to the sign of its average following-month return, with volatility-scaled weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The macro-analogue signal can be built entirely from daily futures prices. It differs from the stock-selection main entry in both instruments and construction, since it takes long or short positions across asset classes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the state matrix from rows where all five 21-session returns exist. Candidate positions are row indices i <= t-21 in the full session index; the forward return is P[i+21]/P[i]-1. If a market's forward return is NaN for some analogues, average over the valid ones. Do not forward-look past the decision date. Break distance ties by the more recent session (use a stable sort). If today's state is incomplete or any state variable has zero standard deviation, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macro-analogue-futures-sajadi-2026 --match yes` (or `--match no --note "..."`)

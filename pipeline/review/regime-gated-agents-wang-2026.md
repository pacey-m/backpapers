# Volatility-Regime Gating of Stock Signals, Hedged Against Equal Weight (`regime-gated-agents-wang-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Multi-Agent Quantitative Investment Strategies (Yile Wang, Mingyu Fan, 2026). https://doi.org/10.20944/preprints202611.3057.v1
- Found by: openalex (`doi:10.20944/preprints202611.3057.v1`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core idea, a regime-gated combination of stock-selection signals compared with equal weighting, can be tested with price-based signals on S&P 500 members. Only the abstract is available, so the signals, regimes and gating rule are our own standard choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY is in the price frame: exclude it from the stock cross-section and give it weight 0. Do not forward-fill across long gaps; skip NaN returns. Compute the Spearman correlation as a Pearson correlation of pandas ranks (no scipy), over stocks that have both a signal at k and returns at k and the next month-end; skip months with fewer than 50 such stocks. Month-end positions are the last session of each calendar month in the window, and the decision date counts as a month-end. The first decisions have only about 11 past months, and the equal-gate fallback applies where needed. Use ceil(0.2 * N) stocks in the long leg, breaking ties by ticker order. If fewer than 50 stocks are eligible, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-gated-agents-wang-2026 --match yes` (or `--match no --note "..."`)

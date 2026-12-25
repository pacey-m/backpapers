# Gold Timing by Currency and Inflation Regimes (`gold-regimes-suvak-2025`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Mining Gold for Regimes (Colin Suvak, Matthew Johnson, Vineer Bhansali, Linda Chang, Jeremie Holdom, 2025). https://doi.org/10.3905/jai.2025.1.242
- Found by: openalex (`doi:10.3905/jai.2025.1.242`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a regime-based tactical allocation to gold, with gold acting as a currency or as an inflation hedge. Both regimes can be approximated with daily ETF prices, although the paper's actual identification procedure is unknown.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align the five series on common dates and drop missing values before computing returns. Month-end values are the last available close of each calendar month in the window; the decision date is the current month-end. If there are fewer than 253 daily prices or 10 month-end values, hold cash. Comparisons are strict. Return zero weights for the signal-only tickers.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gold-regimes-suvak-2025 --match yes` (or `--match no --note "..."`)

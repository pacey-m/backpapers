# Mean-Variance Combination of Fama-MacBeth Pure-Play Portfolios (Price Characteristics) (`pure-play-fmb-mve-schreindorfer-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: The Cost of Compression: A Benchmark for Latent Factor Models (David Schreindorfer, 2026). https://doi.org/10.2139/ssrn.7697602
- Found by: ssrn (`doi:10.2139/ssrn.7697602`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's benchmark is a tradable out-of-sample mean-variance combination of Fama-MacBeth pure-play portfolios. Its 26 characteristics mostly need accounting data, but the method itself can be tested on S&P 500 members using characteristics built from prices only. This is a loose, low-confidence proxy implemented from the abstract.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-ends are the last session of each calendar month in the price index; the current decision date is the latest month-end. The 12 past month-ends are the month-ends strictly before the decision date whose holding window ends on or before the decision date. The last of them is the previous month-end, whose holding window ends today. Daily returns are simple close-to-close returns. For beta, align the stock and SPY returns on the same 252 sessions. Use numpy.linalg.lstsq or pinv for (X'X)^-1 X' to be robust to near-collinearity. If Sigma is singular or b'Sigma b <= 0, return all-zero weights. Drop stocks with any NaN in the required windows rather than filling them. Return weight 0 for SPY.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pure-play-fmb-mve-schreindorfer-2026 --match yes` (or `--match no --note "..."`)

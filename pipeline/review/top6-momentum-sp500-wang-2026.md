# Concentrated Long-Only 12-1 Momentum: Top 6 S&P 500 Winners (`top6-momentum-sp500-wang-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Risk-Adjusted Returns in S&P 500 with Long-Only Cross-Sectional Momentum Strategy (Junhan Wang, 2026). https://doi.org/10.54254/2754-1169/2026.38737
- Found by: openalex (`doi:10.54254/2754-1169/2026.38737`); text used: open-access PDF (https://aemps.ewapub.com/article/view/38737.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper's long-only 12-1 momentum strategy needs only monthly prices of S&P 500 members. The engine's point-in-time SP500 universe supports it directly, and it removes the paper's survivorship bias.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.04, annual return: 0.3579, annual vol: 0.358
- Where: Table 1 (and Section 3.2), optimal portfolio n=6, equal-weighted long-only 12-1 momentum, Jan 2000 to Jul 2026, gross of costs, zero risk-free rate, static constituent list. Section 3.1 states 35.41% annual return instead.

## Notes from extraction to coding
Build month-end closes by resampling the daily price window to the last available session in each calendar month. The current month's last row is the decision date. A signal needs at least 13 month-end rows; skip a stock if either P(m-1) or P(m-12) is NaN. Break ties in the ranking deterministically, for example by ticker. Hold no positions until enough history exists. Only stocks that are members on the decision date can be selected; positions in stocks no longer in the index are closed at the next rebalance by giving them weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review top6-momentum-sp500-wang-2026 --match yes` (or `--match no --note "..."`)

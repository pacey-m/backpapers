# Individual Stock Reversal: Buy Recent Losers, Short Recent Winners (`stock-reversal-brown-2025`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Winners Revert, Losers Revert—Granularity Matters (Rob Brown, Bo Wang, 2025). https://doi.org/10.3905/jbis.2025.1.102
- Found by: openalex (`doi:10.3905/jbis.2025.1.102`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a price-only rule on individual stocks (underweight recent winners, overweight recent losers), which can be tested on point-in-time S&P 500 members. Only the abstract is available, so the score, horizon and portfolio construction are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take the previous month-end close as the last row in the price history whose calendar month is before the decision date's month. Do not forward-fill missing prices. Break ties by ticker name so the result is deterministic. Each long gets +1/n and each short -1/n; make sure floating-point rounding does not push gross exposure above 2 (for example, scale by 0.999999). If fewer than 20 stocks are eligible, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stock-reversal-brown-2025 --match yes` (or `--match no --note "..."`)

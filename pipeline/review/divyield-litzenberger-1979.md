# Dividend Yield Premium: High-Yield minus Low-Yield Equities (`divyield-litzenberger-1979`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The effect of personal taxes and dividends on capital asset prices (Robert H. Litzenberger, Krishna A Ramaswamy, 1979). https://doi.org/10.1016/0304-405x(79)90012-6
- Found by: openalex (`doi:10.1016/0304-405x(79)90012-6`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's idea, that stocks with higher expected dividend yield earn higher returns for the same market risk, can be tested loosely as a beta-neutral spread between high-dividend and low-dividend US equity ETFs. The stock-level predicted-yield signal cannot be rebuilt from adjusted closes, so this is a proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Gross exposure must not exceed 2 through floating-point rounding: if the sum of absolute weights is above 2, scale all weights by 2 / sum (or multiply by 0.999999). Compute returns after aligning all six series on common dates and dropping rows with missing values. SPY must be returned with weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review divyield-litzenberger-1979 --match yes` (or `--match no --note "..."`)

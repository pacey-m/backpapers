# Winners-minus-Losers Momentum Factor (30/30) in S&P 500 Stocks (`momentum-ls-sp500-artmann-2012`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Determinants of Expected Stock Returns: Large Sample Evidence from the German Market (Sabine Artmann, Philipp Finter, Alexander Kempf, 2012). https://doi.org/10.1111/j.1468-5957.2012.02286.x
- Found by: openalex (`doi:10.1111/j.1468-5957.2012.02286.x`); text used: full text (https://www.econstor.eu/bitstream/10419/70130/1/736358048.pdf), read in memory, references and proofs removed (8,807 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's momentum factor (long the top 30% and short the bottom 30% of stocks by past return, equal-weighted, re-formed monthly) needs only prices, so it can be tested on S&P 500 stocks. Its two value factors need accounting data and cannot be built.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Sample and Firm Characteristics); our own choice: S&P 500 members replace the German stocks; price-availability filter; financial firms are not excluded
- Rule 2: found in the paper (Section 2, Sample and Firm Characteristics)
- Rule 3: found in the paper (Section 4.2, Factors); our own choice: rounding the group size down
- Rule 4: found in the paper (Table VII caption)
- Rule 5: found in the paper (Section 4.2, Factors)

## Notes from extraction to coding
Take month-end prices as the last row of each calendar month in the price frame. The decision date is the last session of month M, so month M-1 is the previous calendar month and M-12 is twelve calendar months before M (11 months between the two price points). A stock is eligible only if it has a non-NaN price at all three dates (M-12, M-1 and the decision date); do not forward-fill over long gaps. Sort by momentum with ticker as the tie-breaker so the result is deterministic. Columns that are not current members must get zero weight. Keep the sum of absolute weights at or below 2 despite floating-point rounding, for example by multiplying the weights by (1 - 1e-12). If there is not yet enough history for month M-12, or n is 0, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review momentum-ls-sp500-artmann-2012 --match yes` (or `--match no --note "..."`)

# Small-Minus-Big Size Spread Balanced Across Value Groups (ETF Proxy) (`small-minus-large-etf-spread-karki-2016`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Explaining Stock Returns in Nepal: Application of Single and Multi-factor models (Dipesh Karki, Binam Ghimire, 2016). https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html
- Found by: openalex (`title:explaining stock returns in nepal application of single and multi factor models#small-minus-large-etf-spread`); text used: full text (https://www.scienpress.com/Upload/JFIA%2fVol%205_3_3.pdf), read in memory, references and proofs removed (5,170 characters)
- One of several strategies in this paper: Small minus large ETF spread: Long IWM and short SPY in equal weights of +0.5/-0.5, rebalanced monthly, as a proxy for the paper's size (SMB) factor.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper builds its own Small Minus Big portfolio (three small size/value portfolios minus three big ones) and reports its monthly return. That long-short spread can be tested with US small-cap and large-cap style ETFs, although only as a loose proxy for the Nepalese stock sorts.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.3, Step 1, p. 63); our own choice: Russell 2000 and Russell 1000 ETFs as the small and big groups
- Rule 2: found in the paper (Section 2.3, Step 2, p. 63); our own choice: Style and whole-index ETFs as proxies for the three book-to-market groups
- Rule 3: found in the paper (Section 2.3, equation (1), p. 64)
- Rule 4: found in the paper (Section 2.1, p. 63); our own choice: Resetting the ETF weights at each month-end
- Rule 5: found in the paper (Section 2.3, p. 63)

## Notes from extraction to coding
Return the same fixed weights on every month-end once all six ETFs have a price. The sum of absolute weights is exactly 2; make sure floating-point rounding does not push it above 2 (for example, use 0.333333 for each weight).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review small-minus-large-etf-spread-karki-2016 --match yes` (or `--match no --note "..."`)

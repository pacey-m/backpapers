# High-Minus-Low Value Spread Across Small and Large Stocks (ETF Proxy) (`value-minus-growth-etf-spread-karki-2016`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Explaining Stock Returns in Nepal: Application of Single and Multi-factor models (Dipesh Karki, Binam Ghimire, 2016). https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html
- Found by: openalex (`title:explaining stock returns in nepal application of single and multi factor models#value-minus-growth-etf-spread`); text used: full text (https://www.scienpress.com/Upload/JFIA%2fVol%205_3_3.pdf), read in memory, references and proofs removed (5,170 characters)
- One of several strategies in this paper: Value minus growth ETF spread: Long IWD and short IWF in equal weights of +0.5/-0.5, rebalanced monthly, as a proxy for the paper's value (HML) factor.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a long-short value factor (high minus low book-to-market, averaged over small and big stocks). Book values are not in our data, but small and large value and growth ETFs are a loose proxy that keeps the authors' four-leg construction.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.3, Step 2, p. 63); our own choice: Using IWN, IWD, IWO and IWF as proxies for the four high and low portfolios
- Rule 2: found in the paper (Section 2.3, Step 5, p. 64)
- Rule 3: found in the paper (Section 2.3, Step 1, p. 63); our own choice: Monthly reset of the weights; annual re-sorting left to the index providers

## Notes from extraction to coding
Constant target weights returned on every month-end call: {IWN: 0.5, IWD: 0.5, IWO: -0.5, IWF: -0.5}. Gross exposure is exactly 2.0, so avoid any rounding that would push it above 2. No lookback or warm-up is needed beyond all four tickers having a price.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review value-minus-growth-etf-spread-karki-2016 --match yes` (or `--match no --note "..."`)

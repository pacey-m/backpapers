# Short-Duration minus Long-Duration Equities (Value-Growth Proxy) (`equity-duration-dechow-2004`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Implied Equity Duration: A New Measure of Equity Risk (Patricia Dechow, Richard G. Sloan, Mark T. Soliman, 2004). https://doi.org/10.1023/b:rast.0000028186.44328.3f
- Found by: openalex (`doi:10.1023/b:rast.0000028186.44328.3f`); text used: abstract only (open-access PDF: HTTP 403 for https://deepblue.lib.umich.edu/bitstream/2027.42/47748/1/11142_2004_Article_5272372.pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The duration measure needs accounting data, but it is closely tied to the value/growth split, with value stocks short-duration and growth stocks long-duration. The low-minus-high duration spread can therefore be tested loosely as a long value, short growth ETF spread.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The weights are constant; gross exposure is exactly 2, so do not let floating-point rounding push it above 2. No lookback is needed beyond a valid current close for all four tickers.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review equity-duration-dechow-2004 --match yes` (or `--match no --note "..."`)

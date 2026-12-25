# Buying Indian Equities at Monthly Derivatives Expiry (`expiry-sip-kushala-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Study on Rupee Cost Averaging Through Flexible SIPs (Ashwini V L Kushala, 2026). https://doi.org/10.5281/zenodo.18546366
- Found by: openalex (`doi:10.5281/zenodo.18546366`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract claims that timing purchases to the monthly Indian futures and options expiry adds return, which can be tested as a calendar rule on a US-listed India ETF. The holding period and other details are our assumptions, and the valuation triggers (P/E, yield gap) are not testable with price data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The rule is stateless: compute the target from the dates alone on every session and return 1.0 or 0. Build the expiry dates for the current month, the previous month and the next month, so that d < E <= n works across month ends. n is d plus one business day, skipping only weekends. The month of E decides Thursday or Tuesday (Tuesday if E's month is September 2025 or later). Check the entry condition first. k counts index dates d_i with E < d_i <= d, so on d = E, k = 0. If E is not a NYSE session, the same date comparisons still apply.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review expiry-sip-kushala-2026 --match yes` (or `--match no --note "..."`)

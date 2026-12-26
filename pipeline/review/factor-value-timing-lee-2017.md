# Timing Equity Factors with a Price-Based Value Signal (`factor-value-timing-lee-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Practical Applications of Factors Timing Factors (Wai Lee, 2017). https://doi.org/10.3905/pa.5.3.245
- Found by: openalex (`doi:10.3905/pa.5.3.245`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a testable idea: using a value measure to decide whether an equity factor is cheap or expensive and timing it accordingly. Accounting valuations are unavailable, but a price-based value measure on factor ETFs gives a loose, clearly documented test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 630 rows where both the ETF and SPY have prices. The mean includes the current observation. Return a full target weight set at every month-end, including zeros. SPY's weight is the net hedge and can range from -1.0 to +1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-value-timing-lee-2017 --match yes` (or `--match no --note "..."`)

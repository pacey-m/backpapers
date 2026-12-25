# Country Value from Long-Term Price Reversal (`country-value-reversal-asness-1997`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Parallels Between the Cross-Sectional Predictability of Stock and Country Returns (Clifford S. Asness, John M. Liew, Ross L. Stevens, 1997). https://doi.org/10.3905/jpm.1997.409606
- Found by: openalex (`doi:10.3905/jpm.1997.409606#country-value-via-long-term-reversal`); text used: abstract only (no open full text)
- One of several strategies in this paper: Country value via long-term reversal: A price-only stand-in for the paper's country book-to-market signal: each month, rank the same 18 country ETFs on their return from 30 months ago to 12 months ago, buy the weakest third and short the strongest third.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's country value effect can be approximated with prices alone, using past long-term losers among country ETFs as a stand-in for high book-to-market. This is a long-short value/reversal signal that skips the most recent year, so it is clearly distinct from a momentum entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last row of each calendar month in the history (forward-fill isolated missing days within a month). With month-ends indexed so that m[-1] is the decision month, t-12 is m[-13] and t-30 is m[-31]; at least 31 month-ends are needed, about 650 sessions, which is within the 700-session window. The first decisions in late 2017 use month-ends from mid-2015, so data from 2015-01-01 is sufficient. Make sure the gross exposure does not exceed 2 through floating-point rounding (for example, scale by 0.99999999 if needed).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review country-value-reversal-asness-1997 --match yes` (or `--match no --note "..."`)

# Short Carry in Currency Stress Periods (`crisis-carry-unwind-kohler-2010`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Exchange Rates During Financial Crises (Marion Kohler, 2010). https://www.bis.org/publ/qtrpdf/r_qt1003f.htm
- Found by: openalex (`title:exchange rates during financial crises`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The article is mainly descriptive, but it implies a testable rule: in periods of financial stress, high-interest-rate currencies fall against low-interest-rate ones. Stress can be measured from G10 exchange rates and the trade run on daily currency pairs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Needs at least 521 sessions of returns (500 values of V, each from 21 returns); return zero weights if there is less history or any pair is missing in the window. Use np.percentile with its default linear interpolation on the 500 values of V. The rate difference the engine gives for a pair is assumed to be base minus quote; check the sign convention. Break ranking ties by the order EUR, GBP, AUD, NZD, USD, JPY, CHF, CAD, NOK, SEK (stable sort).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crisis-carry-unwind-kohler-2010 --match yes` (or `--match no --note "..."`)

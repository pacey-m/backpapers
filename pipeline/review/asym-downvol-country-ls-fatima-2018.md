# Asymmetric Downside-Volatility Country ETF Long-Short (`asym-downvol-country-ls-fatima-2018`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Asymmetric impact of shocks on Islamic stock indices: a cross country analysis (Anum Fatima, Abdul Rashid, Atiquzzafar Khan, 2018). https://doi.org/10.1108/jima-04-2017-0043
- Found by: openalex (`doi:10.1108/jima-04-2017-0043`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract finds a leverage effect (bad news raises volatility more than good news) in Islamic stock indices of 18 countries. No trading rule is given, so we turn it into a long-short country-ETF rule that ranks on an asymmetric (downside) volatility forecast. Confidence is low because this is a loose proxy built from the abstract alone.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 61 closes per ETF. Skip any ETF with missing data in the window. If fewer than 8 ETFs are valid, hold no change. Weights for each leg are fixed at 0.25 per position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review asym-downvol-country-ls-fatima-2018 --match yes` (or `--match no --note "..."`)

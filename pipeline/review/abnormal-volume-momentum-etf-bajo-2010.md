# Abnormal Volume Price Continuation on Liquid ETFs (`abnormal-volume-momentum-etf-bajo-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Information Content of Abnormal Trading Volume (Emanuele Bajo, 2010). https://doi.org/10.1111/j.1468-5957.2010.02197.x
- Found by: openalex (`doi:10.1111/j.1468-5957.2010.02197.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports momentum after abnormal-volume days with no reversal, which can be tested with the engine's intraday daily bars, because they carry volume. The test is a loose proxy on liquid ETFs, not on individual stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily-bar volume from the intraday engine. Skip an ETF until it has 61 sessions of history. XLRE launched in late 2015, so it has enough history. Track entry dates per position for the 10-session exit. Return the full target weight vector each call.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review abnormal-volume-momentum-etf-bajo-2010 --match yes` (or `--match no --note "..."`)

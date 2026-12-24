# Overconfidence Composite: Momentum plus Long-Term Reversal in S&P 500 Stocks (`overconfidence-mom-ltr-composite-malmendier-2015`)

- Outcome: **failed** on 2026-12-24 (AI-generated, unverified)
- Paper: On the Verges of Overconfidence (Ulrike M. Malmendier, Timothy Taylor, 2015). https://doi.org/10.1257/jep.29.4.3
- Found by: openalex (`doi:10.1257/jep.29.4.3`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. This is a symposium introduction with no strategy of its own, but it points to the overconfident-investor model of Daniel and Hirshleifer, which predicts momentum together with long-run reversal. I implemented an S&P 500 long-short built from both signals, different from the library's existing country and momentum-only variants.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with fewer than 505 sessions of history. Use positional offsets on the price window (about 700 sessions is available). Weights: +1/N_long for each long name and -1/N_short for each short name, with N at least 1 per leg at the 10% cutoff. Deciles are by score rank.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 505 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review overconfidence-mom-ltr-composite-malmendier-2015 --match yes` (or `--match no --note "..."`)

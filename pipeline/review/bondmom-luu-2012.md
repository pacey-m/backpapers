# Time-Series Momentum in Government Bonds (`bondmom-luu-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Momentum in Government-Bond Markets (Bac Van Luu, Peiyi Yu, 2012). https://doi.org/10.3905/jfi.2012.22.2.072
- Found by: openalex (`doi:10.3905/jfi.2012.22.2.072`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes simple trend-following rules on government bonds, which can be tested with daily settlement prices of US Treasury futures. Only the US market of the paper's six is available, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available close of each calendar month in the history passed in; 13 month-end values are needed for the 12-month signal. Daily returns are simple percentage changes of the back-adjusted series, using the last 63 non-missing returns up to the decision date. Never use price levels other than in ratios.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bondmom-luu-2012 --match yes` (or `--match no --note "..."`)

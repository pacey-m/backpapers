# Lunar Cycle Timing of Global Stock Markets (`lunar-cycle-yuan-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Are investors moonstruck? Lunar phases and stock returns (Kathy Zhichao Yuan, Lu Zheng, Qiaoqiao Zhu, 2006). https://doi.org/10.1016/j.jempfin.2005.06.001
- Found by: openalex (`doi:10.1016/j.jempfin.2005.06.001`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0927539805000691)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is the lunar phase, computable from the calendar, and the traded assets are stock markets that liquid country ETFs can proxy. Only metadata was available, so the details are documented assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the moon age with timestamps only: age = ((date at 12:00 UTC - 2000-01-06 18:14 UTC) in days) % 29.530588853. Get d by stepping forward from the decision date over calendar days and counting Monday-Friday until two are counted. The side currently held can be read from the sign of the existing positions; if there are none, open the target side. Return 'no change' when the sign already matches, even if an ETF's weight has drifted.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lunar-cycle-yuan-2006 --match yes` (or `--match no --note "..."`)

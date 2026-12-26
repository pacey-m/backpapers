# Jump Contagion Timing Across Equity Regions (`jump-contagion-aitsahalia-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Portfolio Choice in Markets with Contagion (Yacine Aït-Sahalia, T. R. Hurd, 2016). https://doi.org/10.1093/jjfinec/nbv024
- Found by: openalex (`doi:10.1093/jjfinec/nbv024`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's core idea (cut or reverse risky positions when downward jumps cluster within and across markets) can be computed from daily closes. Only the abstract is available, so the calibration is our own.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The 60-session standard deviation excludes the current return. At least 560 returns are needed (500-session window plus 60 for the first threshold); before that, return zero weights. Jump indicators for every session in the window use their own trailing 60-return threshold. Use ddof=1. If s_i is 0 or data for an ETF is missing, set its weight to 0. Round with round(q*4)/4 after clipping.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review jump-contagion-aitsahalia-2016 --match yes` (or `--match no --note "..."`)

# Attention-Gated Weekly Momentum in China A-Shares (`participation-gated-china-momentum-liu-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Investor Participation and Time-varying Return Predictability (Canyao Liu, Yang You, Yuxi Yang, Chuan Yu, 2026). https://doi.org/10.2139/ssrn.7793279
- Found by: ssrn (`doi:10.2139/ssrn.7793279`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, and its media-tone and participation data are not free. A price-only proxy can still test the core idea: return chasing (positive autocorrelation) when attention and participation are high, applied to a China equity ETF.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build weekly closes from the daily series, taking the last session of each week. Return weight 0 until 52+ weeks of A values exist. The universe is ASHR only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review participation-gated-china-momentum-liu-2026 --match yes` (or `--match no --note "..."`)

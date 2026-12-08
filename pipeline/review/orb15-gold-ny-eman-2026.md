# 15-Minute Opening Range Breakout on Gold (New York Session) (`orb15-gold-ny-eman-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Historical Performance Evaluation of a Mechanical 15-Minute Opening Range Breakout Strategy in the XAU/USD Market During the New York Session (2016-2025) (Ali Eman, 2026). https://doi.org/10.2139/ssrn.7705242
- Found by: ssrn (`doi:10.2139/ssrn.7705242`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper tests a fully mechanical 15-minute opening-range breakout on gold during the New York session. It can be run intraday on GLD, a US-listed gold ETF, using 15-minute bars. Spot XAU/USD is not in the engine, so GLD is a proxy, and only the abstract is available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 15-minute bars; the first bar of each day (09:30-09:45) defines the range. The first decision is at 10:00, which evaluates the 09:45-10:00 bar. Skip a day if the opening-range bar is missing or if OR_high == OR_low. Keep E, S, T and a traded-today flag in strategy state, and reset them at each new session. On half-days, close at that session's close-1. If R <= 0 (cannot happen given the entry condition, but guard against it), skip the entry.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review orb15-gold-ny-eman-2026 --match yes` (or `--match no --note "..."`)

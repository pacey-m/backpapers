# REIT Timing on Changes in Financial Uncertainty (VIX proxy) (`uncertainty-change-reit-timing-damianov-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Uncertainty and Real Estate Return Predictability: Evidence from U.S. REITs (Damian S. Damianov, Sam Pybis, Yawen Zheng, 2026). https://doi.org/10.1007/s11146-026-10079-2
- Found by: openalex (`doi:10.1007/s11146-026-10079-2`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11146-026-10079-2.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's financial uncertainty index is not on Yahoo, but a monthly change in the VIX is a close, free price-based stand-in. The paper's forecast-based long/short REIT timing rule can then be tested on VNQ, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last available session close of each calendar month for the VIX. On the first month without a prior month-end VIX, hold no position. The weight on ^VIX must always be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review uncertainty-change-reit-timing-damianov-2026 --match yes` (or `--match no --note "..."`)

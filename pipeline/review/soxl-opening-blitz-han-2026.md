# SOXL Opening Blitz (Intraday Proxy) (`soxl-opening-blitz-han-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: FHAT Technical Note 090: SOXL 10-Second Opening Blitz, MFR Divergence, and MUU Earnings Node-Pulse Orders (韩英善, 2026). https://doi.org/10.5281/zenodo.25385263
- Found by: openalex (`doi:10.5281/zenodo.25385263`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a very short SOXL opening-session trade plus a defensive stance based on a money-flow divergence. Only a loose intraday proxy of the opening trade is testable. The 10-second hold cannot be replicated with 1-minute bars.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Intraday strategy with 5-minute bars. At the 09:35 decision, compare the close of the 09:30 bar with its open. If it is up, target +1.0; otherwise 0. At the 10:00 decision, target 0. Flat at all other times.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review soxl-opening-blitz-han-2026 --match yes` (or `--match no --note "..."`)

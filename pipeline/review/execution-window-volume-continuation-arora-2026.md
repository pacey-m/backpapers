# Execution-Window Abnormal-Volume Continuation (`execution-window-volume-continuation-arora-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Candidate Execution-Time Windows and Intraday Market Microstructure: Evidence from High-frequency Volume, Machine Learning, and Trading Tests (Aaditya Arora, Venkata Duvvuri, 2026). https://doi.org/10.2139/ssrn.7685372
- Found by: ssrn (`doi:10.2139/ssrn.7685372`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a trading backtest on prespecified intraday execution windows tied to abnormal volume, but not the rule itself. I implemented a loose, low-confidence proxy: an intraday volume-spike continuation rule in a morning window on liquid US stocks and ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than 20 prior sessions of the 09:30-10:00 bar are available, skip that instrument. Weights are always 1/7 per triggered name regardless of how many trigger. Flatten at 11:00 even if no new signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review execution-window-volume-continuation-arora-2026 --match yes` (or `--match no --note "..."`)

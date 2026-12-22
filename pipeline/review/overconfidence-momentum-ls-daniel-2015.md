# Overconfidence-Driven Momentum Long-Short on S&P 500 Stocks (`overconfidence-momentum-ls-daniel-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Overconfident Investors, Predictable Returns, and Excessive Trading (Kent Daniel, David A. Hirshleifer, 2015). https://doi.org/10.1257/jep.29.4.61
- Found by: openalex (`doi:10.1257/jep.29.4.61`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The review argues that overconfidence produces short-run momentum, and the abstract is enough to build a price-only momentum long-short rule on S&P 500 stocks. Only the abstract was available, so every detail is an assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use position -22 (21 sessions ago) and position -253 (252 sessions ago) of the close history. Drop stocks with NaN in either. Decile size = floor(n/10), at least 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review overconfidence-momentum-ls-daniel-2015 --match yes` (or `--match no --note "..."`)

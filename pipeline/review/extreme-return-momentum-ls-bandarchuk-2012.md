# Extreme-Past-Return Momentum Long-Short (S&P 500) (`extreme-return-momentum-ls-bandarchuk-2012`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Sources of Momentum Profits: Evidence on the Irrelevance of Characteristics (Pavel Bandarchuk, Jens Hilscher, 2012). https://doi.org/10.1093/rof/rfr036
- Found by: openalex (`doi:10.1093/rof/rfr036`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says momentum profits come from trading stocks with extreme past returns. That can be tested with daily prices on S&P 500 members by running a long-short momentum strategy on the extreme tails of past returns.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 'SP500' universe columns available on each decision date. Drop columns with NaN in the window. With about 500 members, 5% is about 25 names per leg; use at least 1 name per leg. Skip the decision if fewer than 40 stocks are valid.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review extreme-return-momentum-ls-bandarchuk-2012 --match yes` (or `--match no --note "..."`)

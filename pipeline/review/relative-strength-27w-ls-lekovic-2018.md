# Levy Relative Strength (Price / 27-Week Average) Long-Short on S&P 500 (`relative-strength-27w-ls-lekovic-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Evidence for and Against the Validity of Efficient Market Hypothesis (Milјan Leković, 2018). https://doi.org/10.2478/ethemes-2018-0022
- Found by: openalex (`doi:10.2478/ethemes-2018-0022`); text used: open-access PDF (https://content.sciendo.com/downloadpdf/journals/ethemes/56/3/article-p369.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. This is a literature review, but it describes several rules that daily prices can test. The most concrete is Levy's relative-strength rule (price divided by its 27-week average, buy the strongest X%). I implement it on point-in-time S&P 500 members, and list the other rules as separate strategies.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the signal only on columns with at least 135 non-NaN closes. If fewer than 50 eligible stocks, hold cash. Use int(round(0.1*N)) names per leg (at least 1).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review relative-strength-27w-ls-lekovic-2018 --match yes` (or `--match no --note "..."`)

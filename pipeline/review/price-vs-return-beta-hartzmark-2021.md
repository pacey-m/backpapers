# Price-Index Beta Bias and Dividend Predictability (`price-vs-return-beta-hartzmark-2021`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Reconsidering Returns (Samuel M. Hartzmark, David H. Solomon, 2021). https://doi.org/10.1093/rfs/hhab015
- Found by: openalex (`doi:10.1093/rfs/hhab015`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a behavioural study of how investors read price indices as if they were returns. The only tradable idea in the abstract is the return predictability from market betas tracking prices more than dividends, and it needs dividend and ex-dividend data that adjusted daily closes do not provide. The full text was not available, so no explicit trading rule was found.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-vs-return-beta-hartzmark-2021 --match yes` (or `--match no --note "..."`)
